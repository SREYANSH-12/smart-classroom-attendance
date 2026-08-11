import uuid
from typing import Sequence
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.subject import Subject
from app.schemas.subject import SubjectCreate, SubjectUpdate


class SubjectRepository:
    async def create(self, db: AsyncSession, obj_in: SubjectCreate) -> Subject:
        subject = Subject(**obj_in.model_dump())
        db.add(subject)
        await db.commit()
        await db.refresh(subject)
        return subject

    async def get_by_id(self, db: AsyncSession, subject_id: uuid.UUID) -> Subject | None:
        result = await db.execute(select(Subject).where(Subject.id == subject_id))
        return result.scalar_one_or_none()

    async def get_by_code(self, db: AsyncSession, code: str) -> Subject | None:
        result = await db.execute(select(Subject).where(Subject.code == code))
        return result.scalar_one_or_none()

    async def list_subjects(
        self, db: AsyncSession, skip: int = 0, limit: int = 100
    ) -> Sequence[Subject]:
        query = select(Subject).offset(skip).limit(limit)
        result = await db.execute(query)
        return result.scalars().all()

    async def update(
        self, db: AsyncSession, subject: Subject, obj_in: SubjectUpdate
    ) -> Subject:
        update_data = obj_in.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(subject, field, value)
        await db.commit()
        await db.refresh(subject)
        return subject

    async def delete(self, db: AsyncSession, subject_id: uuid.UUID) -> bool:
        subject = await self.get_by_id(db, subject_id)
        if not subject:
            return False
        await db.delete(subject)
        await db.commit()
        return True


subject_repository = SubjectRepository()
