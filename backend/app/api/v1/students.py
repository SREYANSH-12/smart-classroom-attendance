import uuid
from typing import Annotated
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies.auth import (
    get_current_active_user,
    require_admin,
    require_authenticated_user,
    require_teacher,
)
from app.core.database import get_db
from app.models.student import EnrollmentStatus
from app.models.user import User
from app.schemas.student import (
    BiometricDeletionResponse,
    StudentConsentRequest,
    StudentConsentResponse,
    StudentCreateRequest,
    StudentListResponse,
    StudentResponse,
    StudentUpdateRequest,
)
from app.services.student_service import student_service

router = APIRouter(prefix="/students", tags=["Student Management"])


@router.post(
    "",
    response_model=StudentResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new student record",
)
async def create_student(
    student_in: StudentCreateRequest,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(require_teacher)],
) -> StudentResponse:
    return await student_service.create_student(db, student_in, current_user)


@router.get(
    "",
    response_model=StudentListResponse,
    summary="List registered students with pagination and filters",
)
async def list_students(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(require_authenticated_user)],
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    search: str | None = Query(default=None, description="Search by name, roll number, or email"),
    department: str | None = Query(default=None),
    enrollment_status: EnrollmentStatus | None = Query(default=None),
    is_active: bool | None = Query(default=None),
) -> StudentListResponse:
    return await student_service.list_students(
        db, page, limit, search, department, enrollment_status, is_active
    )


@router.get(
    "/{student_id}",
    response_model=StudentResponse,
    summary="Retrieve student details by ID",
)
async def get_student(
    student_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(require_authenticated_user)],
) -> StudentResponse:
    return await student_service.get_student(db, student_id)


@router.put(
    "/{student_id}",
    response_model=StudentResponse,
    summary="Update student information",
)
async def update_student(
    student_id: uuid.UUID,
    student_in: StudentUpdateRequest,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(require_admin)],
) -> StudentResponse:
    return await student_service.update_student(db, student_id, student_in, current_user)


@router.post(
    "/{student_id}/deactivate",
    response_model=StudentResponse,
    summary="Deactivate a student account",
)
async def deactivate_student(
    student_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(require_admin)],
) -> StudentResponse:
    return await student_service.update_student(
        db, student_id, StudentUpdateRequest(is_active=False), current_user
    )


# --- Biometric Consent Endpoints ---


@router.post(
    "/{student_id}/consent",
    response_model=StudentConsentResponse,
    summary="Record explicit student biometric consent",
)
async def record_consent(
    student_id: uuid.UUID,
    consent_in: StudentConsentRequest,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(require_teacher)],
) -> StudentConsentResponse:
    return await student_service.record_consent(db, student_id, consent_in, current_user)


@router.get(
    "/{student_id}/consent",
    response_model=StudentConsentResponse,
    summary="Retrieve student biometric consent status",
)
async def get_consent(
    student_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(require_authenticated_user)],
) -> StudentConsentResponse:
    return await student_service.get_consent(db, student_id)


@router.delete(
    "/{student_id}/consent",
    response_model=StudentConsentResponse,
    summary="Revoke student biometric consent",
)
async def revoke_consent(
    student_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(require_teacher)],
) -> StudentConsentResponse:
    return await student_service.revoke_consent(db, student_id, current_user)


# --- Biometric Data Erasure Endpoint ---


@router.delete(
    "/{student_id}/biometrics",
    response_model=BiometricDeletionResponse,
    summary="Right-to-Erasure: Permanently delete student biometric embeddings and samples",
)
async def delete_biometrics(
    student_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(require_admin)],
) -> BiometricDeletionResponse:
    return await student_service.delete_biometrics(db, student_id, current_user)
