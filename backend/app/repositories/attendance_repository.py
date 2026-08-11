import uuid
from typing import Sequence
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.attendance import Attendance, AttendanceStatus, VerificationMethod


class AttendanceRepository:
    async def get_by_student_and_session(
        self, db: AsyncSession, student_id: uuid.UUID, session_id: uuid.UUID
    ) -> Attendance | None:
        result = await db.execute(
            select(Attendance).where(
                Attendance.student_id == student_id,
                Attendance.session_id == session_id,
            )
        )
        return result.scalar_one_or_none()

    async def list_session_attendance(
        self, db: AsyncSession, session_id: uuid.UUID
    ) -> Sequence[Attendance]:
        result = await db.execute(
            select(Attendance).where(Attendance.session_id == session_id)
        )
        return result.scalars().all()

    async def create_attendance(
        self,
        db: AsyncSession,
        student_id: uuid.UUID,
        session_id: uuid.UUID,
        subject_id: uuid.UUID,
        classroom_id: uuid.UUID,
        confidence_score: float,
        camera_id: uuid.UUID | None = None,
        verification_method: VerificationMethod = VerificationMethod.FACE_RECOGNITION,
        status: AttendanceStatus = AttendanceStatus.PRESENT,
    ) -> Attendance:
        attendance = Attendance(
            student_id=student_id,
            session_id=session_id,
            subject_id=subject_id,
            classroom_id=classroom_id,
            camera_id=camera_id,
            status=status,
            verification_method=verification_method,
            recognition_confidence=confidence_score,
        )
        db.add(attendance)
        await db.commit()
        await db.refresh(attendance)
        return attendance


attendance_repository = AttendanceRepository()
