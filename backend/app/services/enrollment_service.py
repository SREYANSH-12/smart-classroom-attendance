import uuid
from typing import Sequence
import numpy as np
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import BaseAppException, ResourceNotFoundException
from app.cv.engine import face_engine
from app.cv.faiss_service import faiss_service
from app.models.face_enrollment import SamplePose
from app.models.student import EnrollmentStatus, Student
from app.models.user import User
from app.repositories.audit_repository import audit_repository
from app.repositories.enrollment_repository import enrollment_repository
from app.repositories.student_repository import student_repository
from app.schemas.enrollment import (
    EnrollmentFinalizeResponse,
    EnrollmentStatusResponse,
    SampleValidationResponse,
)

ALL_REQUIRED_POSES = [
    SamplePose.FRONTAL,
    SamplePose.LEFT,
    SamplePose.RIGHT,
    SamplePose.UP,
    SamplePose.DOWN,
]


class EnrollmentService:
    async def validate_and_save_sample(
        self,
        db: AsyncSession,
        student_id: uuid.UUID,
        sample_pose: SamplePose,
        image_bytes: bytes,
        current_user: User,
    ) -> SampleValidationResponse:
        student = await student_repository.get_by_id(db, student_id)
        if not student:
            raise ResourceNotFoundException("Student", student_id)

        if not student.is_active:
            raise BaseAppException("Inactive students cannot perform face enrollment.", status_code=400)

        # Enforce explicit biometric consent check
        if not student.biometric_consent_given:
            raise BaseAppException(
                "Biometric consent must be explicitly granted before face enrollment.",
                status_code=400,
                code="CONSENT_REQUIRED",
            )

        # Process image sample via FaceEngine
        is_valid, embedding, metrics, message = face_engine.process_enrollment_sample(
            image_bytes, sample_pose
        )

        if not is_valid or embedding is None or metrics is None:
            return SampleValidationResponse(
                is_valid=False,
                sample_pose=sample_pose,
                faces_detected_count=0 if "No face" in message else 2 if "Multiple" in message else 1,
                quality_metrics=metrics,
                message=message,
            )

        # Save embedding sample in DB
        embedding_bytes = embedding.tobytes()
        await enrollment_repository.save_sample(
            db, student_id, sample_pose, metrics, embedding_bytes
        )

        # Check total samples collected
        enrollments = await enrollment_repository.list_for_student(db, student_id)
        completed_poses = [e.sample_pose for e in enrollments]
        all_completed = all(pose in completed_poses for pose in ALL_REQUIRED_POSES)

        if all_completed:
            await self._finalize_student_enrollment(db, student, enrollments, current_user)
        else:
            student.enrollment_status = EnrollmentStatus.ENROLLMENT_IN_PROGRESS
            await db.commit()

        return SampleValidationResponse(
            is_valid=True,
            sample_pose=sample_pose,
            faces_detected_count=1,
            quality_metrics=metrics,
            message="Sample pose validated and saved successfully.",
        )

    async def get_enrollment_status(
        self, db: AsyncSession, student_id: uuid.UUID
    ) -> EnrollmentStatusResponse:
        student = await student_repository.get_by_id(db, student_id)
        if not student:
            raise ResourceNotFoundException("Student", student_id)

        enrollments = await enrollment_repository.list_for_student(db, student_id)
        completed_poses = [e.sample_pose for e in enrollments]
        missing_poses = [pose for pose in ALL_REQUIRED_POSES if pose not in completed_poses]

        return EnrollmentStatusResponse(
            student_id=student_id,
            is_enrolled=student.is_enrolled,
            enrollment_status=student.enrollment_status,
            completed_poses=completed_poses,
            missing_poses=missing_poses,
            representative_embedding_ready=student.representative_vector is not None,
        )

    async def finalize_enrollment(
        self, db: AsyncSession, student_id: uuid.UUID, current_user: User
    ) -> EnrollmentFinalizeResponse:
        student = await student_repository.get_by_id(db, student_id)
        if not student:
            raise ResourceNotFoundException("Student", student_id)

        if not student.biometric_consent_given:
            raise BaseAppException("Biometric consent is required.", status_code=400)

        enrollments = await enrollment_repository.list_for_student(db, student_id)
        completed_poses = [e.sample_pose for e in enrollments]
        missing_poses = [pose for pose in ALL_REQUIRED_POSES if pose not in completed_poses]

        if missing_poses:
            raise BaseAppException(
                f"Cannot finalize enrollment. Missing sample poses: {[p.value for p in missing_poses]}",
                status_code=400,
            )

        updated_student = await self._finalize_student_enrollment(db, student, enrollments, current_user)
        import datetime

        return EnrollmentFinalizeResponse(
            student_id=student_id,
            is_enrolled=updated_student.is_enrolled,
            enrollment_status=updated_student.enrollment_status,
            representative_vector_generated=True,
            timestamp=datetime.datetime.now(datetime.timezone.utc),
        )

    async def _finalize_student_enrollment(
        self,
        db: AsyncSession,
        student: Student,
        enrollments: Sequence[any],
        current_user: User,
    ) -> Student:
        embeddings = [
            np.frombuffer(e.embedding_vector, dtype=np.float32) for e in enrollments
        ]
        rep_vector = face_engine.embedder.compute_representative_embedding(embeddings)

        student.representative_vector = rep_vector.tobytes()
        student.is_enrolled = True
        student.enrollment_status = EnrollmentStatus.ENROLLED
        await db.commit()
        await db.refresh(student)

        # Index vector into active FAISS index
        faiss_service.add_student(student.id, rep_vector)

        await audit_repository.log_event(
            db,
            action="COMPLETE_FACE_ENROLLMENT",
            resource_type="Student",
            resource_id=str(student.id),
            user_id=current_user.id,
            details={"sample_count": len(enrollments)},
        )
        return student


enrollment_service = EnrollmentService()
