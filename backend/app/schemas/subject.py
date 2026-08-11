import uuid
from pydantic import BaseModel, Field


class SubjectBase(BaseModel):
    code: str = Field(..., max_length=20, example="CS-301")
    name: str = Field(..., max_length=200, example="Computer Vision & Deep Learning")
    department: str = Field(..., max_length=100, example="Computer Science")
    credits: int = Field(..., gt=0, example=4)


class SubjectCreate(SubjectBase):
    pass


class SubjectUpdate(BaseModel):
    code: str | None = Field(None, max_length=20)
    name: str | None = Field(None, max_length=200)
    department: str | None = Field(None, max_length=100)
    credits: int | None = Field(None, gt=0)


class SubjectResponse(SubjectBase):
    id: uuid.UUID

    class Config:
        from_attributes = True
