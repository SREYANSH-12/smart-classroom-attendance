import enum
import uuid
from datetime import datetime, timezone
from sqlalchemy import DateTime, Enum, Float, ForeignKey, LargeBinary, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, generate_uuid


class SamplePose(str, enum.Enum):
    FRONTAL = "FRONTAL"
    LEFT = "LEFT"
    RIGHT = "RIGHT"
    UP = "UP"
    DOWN = "DOWN"


class FaceEnrollment(Base):
    __tablename__ = "face_enrollments"
    __table_args__ = (
        UniqueConstraint("student_id", "sample_pose", name="uq_student_pose"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=generate_uuid,
    )
    student_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("students.id", ondelete="CASCADE"),
        nullable=False,
    )
    sample_pose: Mapped[SamplePose] = mapped_column(
        Enum(SamplePose, name="sample_pose_enum"),
        nullable=False,
    )
    quality_score: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )
    blur_score: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )
    illumination_score: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )
    pose_pitch: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )
    pose_yaw: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )
    pose_roll: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )
    embedding_vector: Mapped[bytes] = mapped_column(
        LargeBinary,
        nullable=False,
    )
    captured_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    # Relationship
    student: Mapped["Student"] = relationship("Student", back_populates="enrollments")  # type: ignore # noqa: F821

    def __repr__(self) -> str:
        return f"<FaceEnrollment id={self.id} student_id={self.student_id} pose='{self.sample_pose}'>"
