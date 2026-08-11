import uuid
from typing import Sequence
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.camera import Camera
from app.schemas.camera import CameraCreate, CameraUpdate


class CameraRepository:
    async def create(self, db: AsyncSession, obj_in: CameraCreate) -> Camera:
        camera = Camera(**obj_in.model_dump())
        db.add(camera)
        await db.commit()
        await db.refresh(camera)
        return camera

    async def get_by_id(self, db: AsyncSession, camera_id: uuid.UUID) -> Camera | None:
        result = await db.execute(select(Camera).where(Camera.id == camera_id))
        return result.scalar_one_or_none()

    async def list_cameras(
        self, db: AsyncSession, classroom_id: uuid.UUID | None = None
    ) -> Sequence[Camera]:
        query = select(Camera)
        if classroom_id:
            query = query.where(Camera.classroom_id == classroom_id)
        result = await db.execute(query)
        return result.scalars().all()

    async def update(self, db: AsyncSession, camera: Camera, obj_in: CameraUpdate) -> Camera:
        update_data = obj_in.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(camera, field, value)
        await db.commit()
        await db.refresh(camera)
        return camera

    async def delete(self, db: AsyncSession, camera_id: uuid.UUID) -> bool:
        camera = await self.get_by_id(db, camera_id)
        if not camera:
            return False
        await db.delete(camera)
        await db.commit()
        return True


camera_repository = CameraRepository()
