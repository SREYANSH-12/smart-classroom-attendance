import enum
import uuid
from sqlalchemy import Enum, Float, Integer, String
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, generate_uuid


class ClassroomType(str, enum.Enum):
    THEORY = "THEORY"
    LABORATORY = "LABORATORY"


class Classroom(Base, TimestampMixin):
    __tablename__ = "classrooms"

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=generate_uuid,
    )
    name: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        nullable=False,
    )
    classroom_type: Mapped[ClassroomType] = mapped_column(
        Enum(ClassroomType, name="classroom_type_enum"),
        nullable=False,
    )
    length_meters: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )
    width_meters: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )
    height_meters: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )
    number_of_rows: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )
    total_seats: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    # Relationships
    cameras: Mapped[list["Camera"]] = relationship(  # type: ignore # noqa: F821
        "Camera", back_populates="classroom", cascade="all, delete-orphan"
    )
    sessions: Mapped[list["ClassSession"]] = relationship(  # type: ignore # noqa: F821
        "ClassSession", back_populates="classroom"
    )

    def __repr__(self) -> str:
        return f"<Classroom id={self.id} name='{self.name}' type='{self.classroom_type}'>"
