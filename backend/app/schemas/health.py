from datetime import datetime
from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str = Field(json_schema_extra={"example": "ok"})
    environment: str = Field(json_schema_extra={"example": "development"})
    version: str = Field(json_schema_extra={"example": "1.0.0"})
    timestamp: datetime


class DatabaseHealthResponse(BaseModel):
    status: str = Field(json_schema_extra={"example": "ok"})
    database: str = Field(json_schema_extra={"example": "connected"})
    latency_ms: float = Field(json_schema_extra={"example": 1.45})
    timestamp: datetime
