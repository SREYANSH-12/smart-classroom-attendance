import uuid
from datetime import datetime
from pydantic import BaseModel, Field
from app.models.attendance import AttendanceStatus, VerificationMethod


class AttendanceResponse(BaseModel):
    id: uuid.UUID
    student_id: uuid.UUID
    session_id: uuid.UUID
    camera_id: uuid.UUID | None
    status: AttendanceStatus
    verification_method: VerificationMethod
    confidence_score: float | None
    remarks: str | None
    recorded_at: datetime

    model_config = {"from_attributes": True}


class ProcessFrameResponse(BaseModel):
    success: bool
    student_id: uuid.UUID | None = None
    attendance_marked: bool = False
    confidence: float = 0.0
    liveness_status: str = "UNKNOWN"
    tracker_state: str = "UNSEEN"
    message: str
