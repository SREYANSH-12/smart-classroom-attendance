import uuid
from datetime import date, time
from typing import Sequence
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.class_session import ClassSession, SessionStatus
from app.schemas.session import ClassSessionCreate, ClassSessionUpdate


class SessionRepository:
    async def get_by_id(self, db: AsyncSession, session_id: uuid.UUID) -> ClassSession | None:
        query = (
            select(ClassSession)
            .options(
                selectinload(ClassSession.subject),
                selectinload(ClassSession.classroom),
                selectinload(ClassSession.teacher),
            )
            .where(ClassSession.id == session_id)
        )
        result = await db.execute(query)
        return result.scalar_one_or_none()

    async def get_active_session(self, db: AsyncSession, session_id: uuid.UUID) -> ClassSession | None:
        session = await self.get_by_id(db, session_id)
        if not session or session.status not in (SessionStatus.SCHEDULED, SessionStatus.IN_PROGRESS):
            return None
        return session

    async def create_session(
        self,
        db: AsyncSession,
        obj_in: ClassSessionCreate,
    ) -> ClassSession:
        session = ClassSession(
            subject_id=obj_in.subject_id,
            teacher_id=obj_in.teacher_id,
            classroom_id=obj_in.classroom_id,
            session_date=obj_in.session_date,
            start_time=obj_in.start_time,
            end_time=obj_in.end_time,
            status=SessionStatus.SCHEDULED,
        )
        db.add(session)
        await db.commit()
        return await self.get_by_id(db, session.id)

    async def list_sessions(
        self,
        db: AsyncSession,
        teacher_id: uuid.UUID | None = None,
        classroom_id: uuid.UUID | None = None,
        subject_id: uuid.UUID | None = None,
        session_date: date | None = None,
        status: SessionStatus | None = None,
    ) -> Sequence[ClassSession]:
        query = select(ClassSession).options(
            selectinload(ClassSession.subject),
            selectinload(ClassSession.classroom),
            selectinload(ClassSession.teacher),
        )
        if teacher_id:
            query = query.where(ClassSession.teacher_id == teacher_id)
        if classroom_id:
            query = query.where(ClassSession.classroom_id == classroom_id)
        if subject_id:
            query = query.where(ClassSession.subject_id == subject_id)
        if session_date:
            query = query.where(ClassSession.session_date == session_date)
        if status:
            query = query.where(ClassSession.status == status)

        result = await db.execute(query)
        return result.scalars().all()

    async def update(
        self, db: AsyncSession, session: ClassSession, obj_in: ClassSessionUpdate
    ) -> ClassSession:
        update_data = obj_in.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(session, field, value)
        await db.commit()
        return await self.get_by_id(db, session.id)

    async def update_status(
        self, db: AsyncSession, session: ClassSession, new_status: SessionStatus
    ) -> ClassSession:
        session.status = new_status
        await db.commit()
        return await self.get_by_id(db, session.id)

    async def delete(self, db: AsyncSession, session_id: uuid.UUID) -> bool:
        session = await self.get_by_id(db, session_id)
        if not session:
            return False
        await db.delete(session)
        await db.commit()
        return True


session_repository = SessionRepository()
