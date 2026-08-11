import uuid
from typing import Annotated
from fastapi import APIRouter, Depends, File, Form, Query, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies.auth import (
    require_authenticated_user,
    require_teacher,
)
from app.core.database import get_db
from app.models.face_enrollment import SamplePose
from app.models.user import User
from app.schemas.enrollment import (
    EnrollmentFinalizeResponse,
    EnrollmentStatusResponse,
    SampleValidationResponse,
)
from app.services.enrollment_service import enrollment_service

router = APIRouter(prefix="/enrollment", tags=["Face Enrollment"])


@router.post(
    "/validate-sample",
    response_model=SampleValidationResponse,
    summary="Upload and validate a face enrollment sample pose",
)
async def validate_sample(
    student_id: Annotated[uuid.UUID, Form(description="Student UUID")],
    sample_pose: Annotated[SamplePose, Form(description="Target pose: FRONTAL | LEFT | RIGHT | UP | DOWN")],
    file: Annotated[UploadFile, File(description="Image file payload")],
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(require_teacher)],
) -> SampleValidationResponse:
    image_bytes = await file.read()
    return await enrollment_service.validate_and_save_sample(
        db, student_id, sample_pose, image_bytes, current_user
    )


@router.get(
    "/status/{student_id}",
    response_model=EnrollmentStatusResponse,
    summary="Retrieve face enrollment status and missing pose samples for student",
)
async def get_enrollment_status(
    student_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(require_authenticated_user)],
) -> EnrollmentStatusResponse:
    return await enrollment_service.get_enrollment_status(db, student_id)


@router.post(
    "/finalize",
    response_model=EnrollmentFinalizeResponse,
    summary="Finalize face enrollment and compute representative embedding vector",
)
async def finalize_enrollment(
    student_id: Annotated[uuid.UUID, Query(description="Student UUID")],
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(require_teacher)],
) -> EnrollmentFinalizeResponse:
    return await enrollment_service.finalize_enrollment(db, student_id, current_user)
