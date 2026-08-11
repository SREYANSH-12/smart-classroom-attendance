import uuid
from pydantic import BaseModel, Field
from app.models.classroom import ClassroomType


class ClassroomBase(BaseModel):
    name: str = Field(..., max_length=100, example="Room 101 - Theory Hall")
    classroom_type: ClassroomType = Field(default=ClassroomType.THEORY)
    length_meters: float = Field(..., gt=0, example=12.0)
    width_meters: float = Field(..., gt=0, example=10.0)
    height_meters: float = Field(..., gt=0, example=3.5)
    number_of_rows: int = Field(..., gt=0, example=8)
    total_seats: int = Field(..., gt=0, example=64)


class ClassroomCreate(ClassroomBase):
    pass


class ClassroomUpdate(BaseModel):
    name: str | None = Field(None, max_length=100)
    classroom_type: ClassroomType | None = None
    length_meters: float | None = Field(None, gt=0)
    width_meters: float | None = Field(None, gt=0)
    height_meters: float | None = Field(None, gt=0)
    number_of_rows: int | None = Field(None, gt=0)
    total_seats: int | None = Field(None, gt=0)


class ClassroomResponse(ClassroomBase):
    id: uuid.UUID
    camera_count: int = 0

    class Config:
        from_attributes = True
