import uuid
import numpy as np
import pytest

from app.cv.detector import DetectedFace
from app.cv.faiss_service import FaceVectorIndex
from app.cv.liveness import (
    DevelopmentLivenessProvider,
    LivenessResult,
    LivenessStatus,
)
from app.cv.multi_frame_tracker import FrameState, MultiFrameTracker
from app.cv.quality import QualityEvaluator
from app.cv.recognition_engine import RecognitionEngine
from app.models.face_enrollment import SamplePose


def generate_unit_vector(seed: int = 42) -> np.ndarray:
    rng = np.random.RandomState(seed)
    v = rng.randn(512).astype(np.float32)
    return v / np.linalg.norm(v)


# --- 1, 2, 3: RecognitionEngine Tests ---


def test_recognized_face_and_similarity_threshold():
    from app.cv.faiss_service import faiss_service
    faiss_service.initialize()
    faiss_service.clear()

    student_id = uuid.uuid4()
    enrolled_vec = generate_unit_vector(10)
    faiss_service.add_student_vector(student_id, enrolled_vec)

    engine = RecognitionEngine(threshold=0.65)

    # 1. Matching face above threshold -> RECOGNIZED
    match_ok = engine.recognize(enrolled_vec)
    assert match_ok.is_recognized is True
    assert match_ok.student_id == student_id
    assert match_ok.confidence >= 0.65
    assert match_ok.status == "RECOGNIZED"

    # 2. Unknown / orthogonal face -> UNKNOWN or INSUFFICIENT_CONFIDENCE
    unknown_vec = generate_unit_vector(999)
    match_unknown = engine.recognize(unknown_vec)
    assert match_unknown.is_recognized is False
    assert match_unknown.status in ("UNKNOWN", "INSUFFICIENT_CONFIDENCE")
    assert match_unknown.confidence < 0.65


def test_custom_threshold_filtering():
    from app.cv.faiss_service import faiss_service
    faiss_service.initialize()
    faiss_service.clear()

    student_id = uuid.uuid4()
    v1 = generate_unit_vector(1)
    v2 = generate_unit_vector(2)
    # Blend v1 and v2 so cosine similarity with v1 is ~0.80
    query = v1 * 0.8 + v2 * 0.6
    query = query / np.linalg.norm(query)

    faiss_service.add_student_vector(student_id, v1)

    engine = RecognitionEngine(threshold=0.65)

    # High custom threshold 0.95 should reject match (similarity ~0.80 < 0.95)
    match_high = engine.recognize(query, custom_threshold=0.95)
    assert match_high.is_recognized is False
    assert match_high.status == "INSUFFICIENT_CONFIDENCE"


# --- 4: Low Quality Face Rejection ---


def test_low_quality_face_rejection():
    evaluator = QualityEvaluator()
    dummy_face = DetectedFace(
        bbox=(10, 10, 50, 50),  # Width 40px < Min 80px
        landmarks=np.zeros((5, 2)),
        confidence=0.95,
    )
    img = np.full((100, 100, 3), 120, dtype=np.uint8)

    is_valid, metrics, msg = evaluator.evaluate_quality(img, dummy_face, SamplePose.FRONTAL)
    assert is_valid is False
    assert "Resolution" in msg or (metrics is not None and metrics.face_resolution[0] < 80)


# --- 5, 6, 7: LivenessProvider Tests ---


def test_liveness_provider_results():
    provider = DevelopmentLivenessProvider()
    dummy_face = DetectedFace(
        bbox=(10, 10, 100, 100),
        landmarks=np.zeros((5, 2)),
        confidence=0.95,
    )

    # 5. LIVE
    live_img = np.random.RandomState(42).randint(0, 255, (100, 100, 3), dtype=np.uint8)
    res_live = provider.evaluate_liveness(live_img, dummy_face)
    assert res_live.status == LivenessStatus.LIVE
    assert res_live.confidence > 0.5

    # 6. SPOOF (flat texture variance)
    spoof_img = np.full((100, 100, 3), 120, dtype=np.uint8)
    res_spoof = provider.evaluate_liveness(spoof_img, dummy_face)
    assert res_spoof.status == LivenessStatus.SPOOF

    # 7. UNKNOWN (invalid image)
    empty_img = np.array([], dtype=np.uint8)
    res_unknown = provider.evaluate_liveness(empty_img, dummy_face)
    assert res_unknown.status == LivenessStatus.UNKNOWN


# --- 8, 9, 10, 11, 12: Multi-Frame Confirmation State Machine ---


def test_multi_frame_confirmation_state_machine():
    tracker = MultiFrameTracker(confirmation_matches=5, window_size=10)
    student_id = uuid.uuid4()

    # Initial state: 1 match -> 10. CANDIDATE
    st1, should_mark1 = tracker.process_detection(student_id, is_recognized=True)
    assert st1 == FrameState.CANDIDATE
    assert should_mark1 is False

    # 9. Insufficient confirmation (2, 3, 4 matches)
    for _ in range(3):
        st, should_mark = tracker.process_detection(student_id, is_recognized=True)
        assert st == FrameState.CANDIDATE
        assert should_mark is False

    # 8 & 11. 5th match triggers 11. CONFIRMED -> ATTENDANCE_MARKED
    st5, should_mark5 = tracker.process_detection(student_id, is_recognized=True)
    assert st5 == FrameState.ATTENDANCE_MARKED
    assert should_mark5 is True

    # 12. Cooldown behavior (subsequent detections yield should_mark=False)
    st6, should_mark6 = tracker.process_detection(student_id, is_recognized=True)
    assert st6 in (FrameState.ATTENDANCE_MARKED, FrameState.COOLDOWN)
    assert should_mark6 is False
