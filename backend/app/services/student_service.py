import uuid
from datetime import datetime, timezone
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import BaseAppException, ResourceNotFoundException
from app.models.student import EnrollmentStatus, Student
from app.models.user import User
from app.cv.faiss_service import faiss_service
from app.repositories.audit_repository import audit_repository
from app.repositories.enrollment_repository import enrollment_repository
from app.repositories.student_repository import student_repository
from app.schemas.student import (
    BiometricDeletionResponse,
    StudentConsentRequest,
    StudentConsentResponse,
    StudentCreateRequest,
    StudentListResponse,
    StudentResponse,
    StudentUpdateRequest,
)


class StudentService:
    async def create_student(
        self, db: AsyncSession, student_in: StudentCreateRequest, current_user: User
    ) -> StudentResponse:
        existing_roll = await student_repository.get_by_roll_number(db, student_in.student_roll_number)
        if existing_roll:
            raise BaseAppException(
                message=f"Student with roll number '{student_in.student_roll_number}' already exists.",
                status_code=400,
                code="DUPLICATE_ROLL_NUMBER",
            )

        existing_email = await student_repository.get_by_email(db, student_in.email)
        if existing_email:
            raise BaseAppException(
                message=f"Student with email '{student_in.email}' already exists.",
                status_code=400,
                code="DUPLICATE_EMAIL",
            )

        student = await student_repository.create(db, student_in)
        await audit_repository.log_event(
            db,
            action="CREATE_STUDENT",
            resource_type="Student",
            resource_id=str(student.id),
            user_id=current_user.id,
            details={"roll_number": student.student_roll_number, "email": student.email},
        )
        return StudentResponse.model_validate(student)

    async def get_student(self, db: AsyncSession, student_id: uuid.UUID) -> StudentResponse:
        student = await student_repository.get_by_id(db, student_id)
        if not student:
            raise ResourceNotFoundException("Student", student_id)
        return StudentResponse.model_validate(student)

    async def list_students(
        self,
        db: AsyncSession,
        page: int = 1,
        limit: int = 20,
        search: str | None = None,
        department: str | None = None,
        enrollment_status: EnrollmentStatus | None = None,
        is_active: bool | None = None,
    ) -> StudentListResponse:
        students, total = await student_repository.list_students(
            db, page, limit, search, department, enrollment_status, is_active
        )
        items = [StudentResponse.model_validate(s) for s in students]
        return StudentListResponse(total=total, page=page, limit=limit, items=items)

    async def update_student(
        self,
        db: AsyncSession,
        student_id: uuid.UUID,
        student_in: StudentUpdateRequest,
        current_user: User,
    ) -> StudentResponse:
        student = await student_repository.get_by_id(db, student_id)
        if not student:
            raise ResourceNotFoundException("Student", student_id)

        if student_in.email and student_in.email != student.email:
            existing = await student_repository.get_by_email(db, student_in.email)
            if existing:
                raise BaseAppException(
                    message=f"Student with email '{student_in.email}' already exists.",
                    status_code=400,
                    code="DUPLICATE_EMAIL",
                )

        updated_student = await student_repository.update(db, student, student_in)
        await audit_repository.log_event(
            db,
            action="UPDATE_STUDENT",
            resource_type="Student",
            resource_id=str(student_id),
            user_id=current_user.id,
        )
        return StudentResponse.model_validate(updated_student)

    async def record_consent(
        self,
        db: AsyncSession,
        student_id: uuid.UUID,
        consent_in: StudentConsentRequest,
        current_user: User,
    ) -> StudentConsentResponse:
        student = await student_repository.get_by_id(db, student_id)
        if not student:
            raise ResourceNotFoundException("Student", student_id)

        now = datetime.now(timezone.utc)
        updated_student = await student_repository.update_consent(
            db,
            student,
            consent_given=consent_in.biometric_consent_given,
            policy_version=consent_in.consent_policy_version,
            recorded_by_id=current_user.id,
            timestamp=now,
        )

        action = "GRANT_BIOMETRIC_CONSENT" if consent_in.biometric_consent_given else "REVOKE_BIOMETRIC_CONSENT"
        await audit_repository.log_event(
            db,
            action=action,
            resource_type="Student",
            resource_id=str(student_id),
            user_id=current_user.id,
            details={"policy_version": consent_in.consent_policy_version},
        )

        return StudentConsentResponse.model_validate(updated_student)

    async def get_consent(self, db: AsyncSession, student_id: uuid.UUID) -> StudentConsentResponse:
        student = await student_repository.get_by_id(db, student_id)
        if not student:
            raise ResourceNotFoundException("Student", student_id)
        return StudentConsentResponse.model_validate(student)

    async def revoke_consent(
        self, db: AsyncSession, student_id: uuid.UUID, current_user: User
    ) -> StudentConsentResponse:
        student = await student_repository.get_by_id(db, student_id)
        if not student:
            raise ResourceNotFoundException("Student", student_id)

        now = datetime.now(timezone.utc)
        # Purge biometric enrollment samples and FAISS vector when consent is revoked
        await enrollment_repository.delete_all_for_student(db, student_id)
        faiss_service.remove_student(student_id)

        updated_student = await student_repository.update_consent(
            db,
            student,
            consent_given=False,
            policy_version=student.consent_policy_version or "v1.0",
            recorded_by_id=current_user.id,
            timestamp=now,
        )

        await audit_repository.log_event(
            db,
            action="REVOKE_BIOMETRIC_CONSENT",
            resource_type="Student",
            resource_id=str(student_id),
            user_id=current_user.id,
        )

        return StudentConsentResponse.model_validate(updated_student)

    async def delete_biometrics(
        self, db: AsyncSession, student_id: uuid.UUID, current_user: User
    ) -> BiometricDeletionResponse:
        """Right-to-Erasure Workflow: Purges face samples & representative embedding vector."""
        student = await student_repository.get_by_id(db, student_id)
        if not student:
            raise ResourceNotFoundException("Student", student_id)

        deleted_samples_count = await enrollment_repository.delete_all_for_student(db, student_id)
        faiss_service.remove_student(student_id)

        now = datetime.now(timezone.utc)
        student.is_enrolled = False
        student.representative_vector = None
        student.enrollment_status = EnrollmentStatus.BIOMETRIC_REVOKED
        student.biometric_consent_given = False
        student.consent_revocation_timestamp = now
        await db.commit()

        await audit_repository.log_event(
            db,
            action="DELETE_BIOMETRIC_DATA",
            resource_type="Student",
            resource_id=str(student_id),
            user_id=current_user.id,
            details={"deleted_samples_count": deleted_samples_count},
        )

        return BiometricDeletionResponse(
            student_id=student_id,
            biometrics_deleted=True,
            face_samples_removed=deleted_samples_count,
            representative_vector_cleared=True,
            enrollment_status=EnrollmentStatus.BIOMETRIC_REVOKED,
            timestamp=now,
        )


student_service = StudentService()
