from datetime import datetime, timedelta, timezone
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.exceptions import BaseAppException, ForbiddenException, UnauthorizedException
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_jwt_token,
    hash_password,
    verify_password,
)
from app.models.user import User, UserRole
from app.repositories.refresh_token_repository import refresh_token_repository
from app.repositories.user_repository import user_repository
from app.schemas.auth import (
    MessageResponse,
    TokenRefreshRequest,
    TokenResponse,
    UserLoginRequest,
    UserRegisterRequest,
    UserResponse,
)


class AuthService:
    async def login(self, db: AsyncSession, login_in: UserLoginRequest) -> TokenResponse:
        user = await user_repository.get_by_email(db, login_in.email)
        if not user:
            raise UnauthorizedException("Invalid email or password.")

        if not user.is_active:
            raise UnauthorizedException("User account is inactive.")

        if not verify_password(login_in.password, user.password_hash):
            raise UnauthorizedException("Invalid email or password.")

        # Generate tokens
        access_token = create_access_token(subject=user.id, role=user.role.value)
        refresh_token = create_refresh_token(subject=user.id, role=user.role.value)

        # Store refresh token in DB
        refresh_expires_at = datetime.now(timezone.utc) + timedelta(
            days=settings.JWT_REFRESH_TOKEN_EXPIRE_DAYS
        )
        await refresh_token_repository.create_token(
            db,
            user_id=user.id,
            token=refresh_token,
            expires_at=refresh_expires_at,
        )

        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
            expires_in=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            user=UserResponse.model_validate(user),
        )

    async def register(
        self,
        db: AsyncSession,
        register_in: UserRegisterRequest,
        current_user: User | None = None,
    ) -> UserResponse:
        user_count = await user_repository.count_users(db)

        # Enforce registration administrative policy
        if user_count > 0:
            if not current_user:
                raise UnauthorizedException("Authentication required to register new users.")
            if current_user.role not in [UserRole.ADMIN, UserRole.SUPER_ADMIN]:
                raise ForbiddenException("Only administrators can register new users.")

        # Check existing user
        existing_user = await user_repository.get_by_email(db, register_in.email)
        if existing_user:
            raise BaseAppException(
                message="A user with this email address already exists.",
                status_code=400,
                code="USER_ALREADY_EXISTS",
            )

        hashed_pwd = hash_password(register_in.password)
        new_user = await user_repository.create(
            db,
            email=register_in.email,
            hashed_password=hashed_pwd,
            full_name=register_in.full_name,
            role=register_in.role,
        )
        return UserResponse.model_validate(new_user)

    async def refresh_tokens(
        self,
        db: AsyncSession,
        refresh_in: TokenRefreshRequest,
    ) -> TokenResponse:
        payload = decode_jwt_token(refresh_in.refresh_token, expected_type="refresh")
        user_id_str = payload.get("sub")
        if not user_id_str:
            raise UnauthorizedException("Invalid token payload.")

        # Verify refresh token in DB
        db_token = await refresh_token_repository.get_valid_token(db, refresh_in.refresh_token)
        if not db_token:
            raise UnauthorizedException("Invalid or revoked refresh token.")

        # Revoke old refresh token (token rotation)
        await refresh_token_repository.revoke_token(db, refresh_in.refresh_token)

        # Get user
        import uuid

        user = await user_repository.get_by_id(db, uuid.UUID(user_id_str))
        if not user or not user.is_active:
            raise UnauthorizedException("User account is inactive or not found.")

        # Generate new token pair
        new_access_token = create_access_token(subject=user.id, role=user.role.value)
        new_refresh_token = create_refresh_token(subject=user.id, role=user.role.value)

        # Store new refresh token
        new_expires_at = datetime.now(timezone.utc) + timedelta(
            days=settings.JWT_REFRESH_TOKEN_EXPIRE_DAYS
        )
        await refresh_token_repository.create_token(
            db,
            user_id=user.id,
            token=new_refresh_token,
            expires_at=new_expires_at,
        )

        return TokenResponse(
            access_token=new_access_token,
            refresh_token=new_refresh_token,
            token_type="bearer",
            expires_in=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            user=UserResponse.model_validate(user),
        )

    async def logout(
        self,
        db: AsyncSession,
        refresh_in: TokenRefreshRequest,
    ) -> MessageResponse:
        await refresh_token_repository.revoke_token(db, refresh_in.refresh_token)
        return MessageResponse(message="Successfully logged out.")


auth_service = AuthService()
