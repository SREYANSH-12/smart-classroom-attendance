import uuid
from datetime import date, time
from pydantic import BaseModel, Field
from app.models.class_session import SessionStatus


class ClassSessionBase(BaseModel):
    subject_id: uuid.UUID
    classroom_id: uuid.UUID
    teacher_id: uuid.UUID
    session_date: date
    start_time: time
    end_time: time


class ClassSessionCreate(ClassSessionBase):
    pass


class ClassSessionUpdate(BaseModel):
    subject_id: uuid.UUID | None = None
    classroom_id: uuid.UUID | None = None
    teacher_id: uuid.UUID | None = None
    session_date: date | None = None
    start_time: time | None = None
    end_time: time | None = None
    status: SessionStatus | None = None


class ClassSessionResponse(ClassSessionBase):
    id: uuid.UUID
    status: SessionStatus
    subject_name: str | None = None
    subject_code: str | None = None
    classroom_name: str | None = None
    teacher_name: str | None = None

    class Config:
        from_attributes = True
