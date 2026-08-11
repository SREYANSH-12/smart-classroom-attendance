import uuid
from pydantic import BaseModel, Field


class CameraBase(BaseModel):
    name: str = Field(..., max_length=100, example="Front Classroom Camera")
    classroom_id: uuid.UUID
    rtsp_url: str = Field(..., max_length=500, example="rtsp://admin:pass@192.168.1.100/stream1")
    position_x: float = Field(..., example=6.0)
    position_y: float = Field(..., example=0.5)
    position_z: float = Field(..., example=3.0)
    orientation_pitch: float = Field(..., example=-15.0)
    orientation_yaw: float = Field(..., example=0.0)
    fov_degrees: float = Field(..., gt=0, le=180, example=90.0)
    is_active: bool = True


class CameraCreate(CameraBase):
    pass


class CameraUpdate(BaseModel):
    name: str | None = Field(None, max_length=100)
    rtsp_url: str | None = Field(None, max_length=500)
    position_x: float | None = None
    position_y: float | None = None
    position_z: float | None = None
    orientation_pitch: float | None = None
    orientation_yaw: float | None = None
    fov_degrees: float | None = Field(None, gt=0, le=180)
    is_active: bool | None = None


class CameraResponse(BaseModel):
    id: uuid.UUID
    classroom_id: uuid.UUID
    name: str
    rtsp_url: str
    position_x: float
    position_y: float
    position_z: float
    orientation_pitch: float
    orientation_yaw: float
    fov_degrees: float
    is_active: bool

    class Config:
        from_attributes = True


class CameraHealthResponse(BaseModel):
    camera_id: uuid.UUID
    name: str
    is_active: bool
    status: str
    fps: float
    latency_ms: float
    frame_drop_rate: float
