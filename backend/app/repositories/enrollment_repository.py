import uuid
from typing import Sequence
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.face_enrollment import FaceEnrollment, SamplePose
from app.schemas.enrollment import QualityMetrics


class EnrollmentRepository:
    async def get_by_student_and_pose(
        self, db: AsyncSession, student_id: uuid.UUID, pose: SamplePose
    ) -> FaceEnrollment | None:
        result = await db.execute(
            select(FaceEnrollment).where(
                FaceEnrollment.student_id == student_id,
                FaceEnrollment.sample_pose == pose,
            )
        )
        return result.scalar_one_or_none()

    async def list_for_student(
        self, db: AsyncSession, student_id: uuid.UUID
    ) -> Sequence[FaceEnrollment]:
        result = await db.execute(
            select(FaceEnrollment).where(FaceEnrollment.student_id == student_id)
        )
        return result.scalars().all()

    async def save_sample(
        self,
        db: AsyncSession,
        student_id: uuid.UUID,
        pose: SamplePose,
        quality_metrics: QualityMetrics,
        embedding_bytes: bytes,
    ) -> FaceEnrollment:
        # Check if pose sample exists and overwrite or create
        existing = await self.get_by_student_and_pose(db, student_id, pose)
        if existing:
            existing.quality_score = round(
                (quality_metrics.blur_score + quality_metrics.illumination_score) / 2.0, 2
            )
            existing.blur_score = quality_metrics.blur_score
            existing.illumination_score = quality_metrics.illumination_score
            existing.pose_pitch = quality_metrics.pose_pitch
            existing.pose_yaw = quality_metrics.pose_yaw
            existing.pose_roll = quality_metrics.pose_roll
            existing.embedding_vector = embedding_bytes
            await db.commit()
            await db.refresh(existing)
            return existing

        enrollment = FaceEnrollment(
            student_id=student_id,
            sample_pose=pose,
            quality_score=round(
                (quality_metrics.blur_score + quality_metrics.illumination_score) / 2.0, 2
            ),
            blur_score=quality_metrics.blur_score,
            illumination_score=quality_metrics.illumination_score,
            pose_pitch=quality_metrics.pose_pitch,
            pose_yaw=quality_metrics.pose_yaw,
            pose_roll=quality_metrics.pose_roll,
            embedding_vector=embedding_bytes,
        )
        db.add(enrollment)
        await db.commit()
        await db.refresh(enrollment)
        return enrollment

    async def delete_all_for_student(self, db: AsyncSession, student_id: uuid.UUID) -> int:
        result = await db.execute(
            delete(FaceEnrollment).where(FaceEnrollment.student_id == student_id)
        )
        await db.commit()
        return result.rowcount


enrollment_repository = EnrollmentRepository()
