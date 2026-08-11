import uuid
from dataclasses import dataclass
import numpy as np

from app.core.config import settings
from app.cv.faiss_service import faiss_service


@dataclass
class RecognitionMatch:
    student_id: uuid.UUID | None
    confidence: float
    is_recognized: bool
    status: str  # "RECOGNIZED" | "UNKNOWN" | "INSUFFICIENT_CONFIDENCE"
    message: str


class RecognitionEngine:
    """Encapsulates vector search against FAISS and enforces recognition thresholds."""

    def __init__(self, threshold: float = settings.RECOGNITION_THRESHOLD) -> None:
        self.threshold = threshold

    def recognize(
        self, face_embedding: np.ndarray | bytes, custom_threshold: float | None = None
    ) -> RecognitionMatch:
        thresh = custom_threshold if custom_threshold is not None else self.threshold

        matches = faiss_service.search_nearest(face_embedding, top_k=1)
        if not matches:
            return RecognitionMatch(
                student_id=None,
                confidence=0.0,
                is_recognized=False,
                status="UNKNOWN",
                message="No enrolled student vector matched the input face embedding.",
            )

        top_student_id, confidence = matches[0]

        if confidence >= thresh:
            return RecognitionMatch(
                student_id=top_student_id,
                confidence=round(confidence, 4),
                is_recognized=True,
                status="RECOGNIZED",
                message=f"Recognized student_id={top_student_id} with confidence={confidence:.4f}.",
            )

        return RecognitionMatch(
            student_id=None,
            confidence=round(confidence, 4),
            is_recognized=False,
            status="INSUFFICIENT_CONFIDENCE",
            message=f"Matched student_id={top_student_id} but similarity {confidence:.4f} is below threshold {thresh}.",
        )


recognition_engine = RecognitionEngine()
