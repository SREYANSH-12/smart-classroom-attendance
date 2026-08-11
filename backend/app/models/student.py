import enum
import uuid
from datetime import datetime
from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, LargeBinary, String
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, generate_uuid


class EnrollmentStatus(str, enum.Enum):
    NOT_ENROLLED = "NOT_ENROLLED"
    ENROLLMENT_IN_PROGRESS = "ENROLLMENT_IN_PROGRESS"
    ENROLLED = "ENROLLED"
    REQUIRES_REENROLLMENT = "REQUIRES_REENROLLMENT"
    BIOMETRIC_REVOKED = "BIOMETRIC_REVOKED"


class Student(Base, TimestampMixin):
    __tablename__ = "students"

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=generate_uuid,
    )
    student_roll_number: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False,
        index=True,
    )
    first_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )
    last_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )
    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False,
        index=True,
    )
    department: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )
    batch_year: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )

    # Privacy & Consent Tracking
    biometric_consent_given: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
    )
    consent_timestamp: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    consent_policy_version: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True,
    )
    consent_recorded_by_id: Mapped[uuid.UUID | None] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    consent_revocation_timestamp: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    # Biometric Enrollment Status
    is_enrolled: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
    )
    enrollment_status: Mapped[EnrollmentStatus] = mapped_column(
        Enum(EnrollmentStatus, name="enrollment_status_enum"),
        default=EnrollmentStatus.NOT_ENROLLED,
        nullable=False,
    )
    representative_vector: Mapped[bytes | None] = mapped_column(
        LargeBinary,
        nullable=True,
    )

    # Relationships
    consent_recorded_by: Mapped["User | None"] = relationship("User")  # type: ignore # noqa: F821
    enrollments: Mapped[list["FaceEnrollment"]] = relationship(  # type: ignore # noqa: F821
        "FaceEnrollment", back_populates="student", cascade="all, delete-orphan"
    )
    attendance_records: Mapped[list["Attendance"]] = relationship(  # type: ignore # noqa: F821
        "Attendance", back_populates="student", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Student id={self.id} roll='{self.student_roll_number}' status='{self.enrollment_status}'>"
