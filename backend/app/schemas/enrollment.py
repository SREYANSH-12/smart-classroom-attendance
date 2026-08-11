import uuid
from datetime import datetime
from pydantic import BaseModel, Field

from app.models.face_enrollment import SamplePose
from app.models.student import EnrollmentStatus


class QualityMetrics(BaseModel):
    blur_score: float = Field(description="Variance of Laplacian (blur metric)")
    illumination_score: float = Field(description="Mean pixel brightness")
    face_resolution: tuple[int, int] = Field(description="(width, height) of bounding box")
    pose_pitch: float = Field(description="Head pitch angle in degrees")
    pose_yaw: float = Field(description="Head yaw angle in degrees")
    pose_roll: float = Field(description="Head roll angle in degrees")


class SampleValidationResponse(BaseModel):
    is_valid: bool
    sample_pose: SamplePose
    faces_detected_count: int
    quality_metrics: QualityMetrics | None = None
    message: str


class EnrollmentStatusResponse(BaseModel):
    student_id: uuid.UUID
    is_enrolled: bool
    enrollment_status: EnrollmentStatus
    completed_poses: list[SamplePose]
    missing_poses: list[SamplePose]
    representative_embedding_ready: bool


class EnrollmentFinalizeResponse(BaseModel):
    student_id: uuid.UUID
    is_enrolled: bool
    enrollment_status: EnrollmentStatus
    representative_vector_generated: bool
    timestamp: datetime
