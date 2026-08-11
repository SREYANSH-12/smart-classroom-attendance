import uuid
from typing import Sequence
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.camera import Camera
from app.models.classroom import Classroom
from app.schemas.classroom import ClassroomCreate, ClassroomUpdate


class ClassroomRepository:
    async def create(self, db: AsyncSession, obj_in: ClassroomCreate) -> Classroom:
        classroom = Classroom(**obj_in.model_dump())
        db.add(classroom)
        await db.commit()
        await db.refresh(classroom)
        return classroom

    async def get_by_id(self, db: AsyncSession, classroom_id: uuid.UUID) -> Classroom | None:
        result = await db.execute(select(Classroom).where(Classroom.id == classroom_id))
        return result.scalar_one_or_none()

    async def get_by_name(self, db: AsyncSession, name: str) -> Classroom | None:
        result = await db.execute(select(Classroom).where(Classroom.name == name))
        return result.scalar_one_or_none()

    async def list_classrooms(
        self, db: AsyncSession, skip: int = 0, limit: int = 100
    ) -> Sequence[tuple[Classroom, int]]:
        query = (
            select(Classroom, func.count(Camera.id).label("camera_count"))
            .outerjoin(Camera, Classroom.id == Camera.classroom_id)
            .group_by(Classroom.id)
            .offset(skip)
            .limit(limit)
        )
        result = await db.execute(query)
        return result.all()

    async def update(
        self, db: AsyncSession, classroom: Classroom, obj_in: ClassroomUpdate
    ) -> Classroom:
        update_data = obj_in.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(classroom, field, value)
        await db.commit()
        await db.refresh(classroom)
        return classroom

    async def delete(self, db: AsyncSession, classroom_id: uuid.UUID) -> bool:
        classroom = await self.get_by_id(db, classroom_id)
        if not classroom:
            return False
        await db.delete(classroom)
        await db.commit()
        return True


classroom_repository = ClassroomRepository()
