import uuid
from datetime import datetime, timezone
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.refresh_token import RefreshToken


class RefreshTokenRepository:
    async def create_token(
        self,
        db: AsyncSession,
        user_id: uuid.UUID,
        token: str,
        expires_at: datetime,
    ) -> RefreshToken:
        db_token = RefreshToken(
            user_id=user_id,
            token=token,
            expires_at=expires_at,
            revoked=False,
        )
        db.add(db_token)
        await db.commit()
        await db.refresh(db_token)
        return db_token

    async def get_valid_token(
        self,
        db: AsyncSession,
        token: str,
    ) -> RefreshToken | None:
        now = datetime.now(timezone.utc)
        result = await db.execute(
            select(RefreshToken).where(
                RefreshToken.token == token,
                RefreshToken.revoked == False,  # noqa: E712
                RefreshToken.expires_at > now,
            )
        )
        return result.scalar_one_or_none()

    async def revoke_token(
        self,
        db: AsyncSession,
        token: str,
    ) -> bool:
        result = await db.execute(
            update(RefreshToken)
            .where(RefreshToken.token == token)
            .values(revoked=True)
        )
        await db.commit()
        return result.rowcount > 0

    async def revoke_all_for_user(
        self,
        db: AsyncSession,
        user_id: uuid.UUID,
    ) -> int:
        result = await db.execute(
            update(RefreshToken)
            .where(RefreshToken.user_id == user_id, RefreshToken.revoked == False)  # noqa: E712
            .values(revoked=True)
        )
        await db.commit()
        return result.rowcount


refresh_token_repository = RefreshTokenRepository()
