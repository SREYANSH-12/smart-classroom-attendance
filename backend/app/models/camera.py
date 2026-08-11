import uuid
from sqlalchemy import Boolean, Float, ForeignKey, Index, String
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, generate_uuid


class Camera(Base, TimestampMixin):
    __tablename__ = "cameras"
    __table_args__ = (
        Index("idx_cameras_classroom", "classroom_id"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=generate_uuid,
    )
    classroom_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("classrooms.id", ondelete="CASCADE"),
        nullable=False,
    )
    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )
    rtsp_url: Mapped[str] = mapped_column(
        String(500),
        nullable=False,
    )
    position_x: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )
    position_y: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )
    position_z: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )
    orientation_pitch: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )
    orientation_yaw: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )
    fov_degrees: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )

    # Relationships
    classroom: Mapped["Classroom"] = relationship("Classroom", back_populates="cameras")  # type: ignore # noqa: F821

    def __repr__(self) -> str:
        return f"<Camera id={self.id} name='{self.name}' classroom_id={self.classroom_id}>"
