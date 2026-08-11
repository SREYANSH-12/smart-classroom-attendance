import uuid
from sqlalchemy import Integer, String
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, generate_uuid


class Subject(Base, TimestampMixin):
    __tablename__ = "subjects"

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=generate_uuid,
    )
    code: Mapped[str] = mapped_column(
        String(20),
        unique=True,
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )
    department: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )
    credits: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    # Relationships
    sessions: Mapped[list["ClassSession"]] = relationship(  # type: ignore # noqa: F821
        "ClassSession", back_populates="subject"
    )

    def __repr__(self) -> str:
        return f"<Subject id={self.id} code='{self.code}' name='{self.name}'>"
