import uuid
from datetime import datetime
from pydantic import BaseModel, EmailStr, Field

from app.models.student import EnrollmentStatus


class StudentCreateRequest(BaseModel):
    student_roll_number: str = Field(min_length=2, max_length=50, description="University Roll / Reg Number")
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    email: EmailStr = Field(description="Academic email address")
    department: str = Field(min_length=2, max_length=100)
    batch_year: str = Field(min_length=2, max_length=20)


class StudentUpdateRequest(BaseModel):
    first_name: str | None = Field(default=None, min_length=1, max_length=100)
    last_name: str | None = Field(default=None, min_length=1, max_length=100)
    email: EmailStr | None = Field(default=None)
    department: str | None = Field(default=None, min_length=2, max_length=100)
    batch_year: str | None = Field(default=None, min_length=2, max_length=20)
    is_active: bool | None = Field(default=None)


class StudentConsentRequest(BaseModel):
    biometric_consent_given: bool = Field(description="Explicit consent grant boolean")
    consent_policy_version: str = Field(default="v1.0", description="Version of biometric policy signed")


class StudentConsentResponse(BaseModel):
    id: uuid.UUID = Field(alias="student_id")
    biometric_consent_given: bool
    consent_timestamp: datetime | None
    consent_policy_version: str | None
    consent_recorded_by_id: uuid.UUID | None
    consent_revocation_timestamp: datetime | None

    model_config = {"from_attributes": True, "populate_by_name": True}


class StudentResponse(BaseModel):
    id: uuid.UUID
    student_roll_number: str
    first_name: str
    last_name: str
    email: EmailStr
    department: str
    batch_year: str
    is_active: bool
    biometric_consent_given: bool
    consent_timestamp: datetime | None
    consent_policy_version: str | None
    is_enrolled: bool
    enrollment_status: EnrollmentStatus
    created_at: datetime
    updated_at: datetime

    # NOTE: representative_vector is explicitly omitted for security compliance!
    model_config = {"from_attributes": True}


class StudentListResponse(BaseModel):
    total: int
    page: int
    limit: int
    items: list[StudentResponse]


class BiometricDeletionResponse(BaseModel):
    student_id: uuid.UUID
    biometrics_deleted: bool
    face_samples_removed: int
    representative_vector_cleared: bool
    enrollment_status: EnrollmentStatus
    timestamp: datetime
