import uuid
from typing import Sequence
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User, UserRole


class UserRepository:
    async def get_by_id(self, db: AsyncSession, user_id: uuid.UUID) -> User | None:
        result = await db.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()

    async def get_by_email(self, db: AsyncSession, email: str) -> User | None:
        result = await db.execute(select(User).where(User.email == email.lower().strip()))
        return result.scalar_one_or_none()

    async def count_users(self, db: AsyncSession) -> int:
        result = await db.execute(select(User))
        return len(result.scalars().all())

    async def create(
        self,
        db: AsyncSession,
        email: str,
        hashed_password: str,
        full_name: str,
        role: UserRole = UserRole.TEACHER,
    ) -> User:
        user = User(
            email=email.lower().strip(),
            password_hash=hashed_password,
            full_name=full_name,
            role=role,
            is_active=True,
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)
        return user


user_repository = UserRepository()
