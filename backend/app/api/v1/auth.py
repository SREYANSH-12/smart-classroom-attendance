from typing import Annotated
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies.auth import get_current_active_user, security_scheme
from app.core.database import get_db
from app.core.security import decode_jwt_token
from app.models.user import User
from app.repositories.user_repository import user_repository
from app.schemas.auth import (
    MessageResponse,
    TokenRefreshRequest,
    TokenResponse,
    UserLoginRequest,
    UserRegisterRequest,
    UserResponse,
)
from app.services.auth_service import auth_service

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user account (Restricted to Administrators)",
)
async def register(
    register_in: UserRegisterRequest,
    db: Annotated[AsyncSession, Depends(get_db)],
    credentials: Annotated[dict | None, Depends(security_scheme)] = None,
) -> UserResponse:
    """Registers a new user.

    Enforces administrative policy: Public registration is disallowed when users exist.
    If users exist in the database, registration requires valid Administrator token.
    """
    current_user: User | None = None
    if credentials and hasattr(credentials, "credentials"):
        try:
            payload = decode_jwt_token(credentials.credentials, expected_type="access")
            import uuid

            user_id = uuid.UUID(payload.get("sub", ""))
            current_user = await user_repository.get_by_id(db, user_id)
        except Exception:
            current_user = None

    return await auth_service.register(db, register_in, current_user=current_user)


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Authenticate user and return JWT access and refresh tokens",
)
async def login(
    login_in: UserLoginRequest,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> TokenResponse:
    """Authenticates user email and password, issuing access and refresh tokens."""
    return await auth_service.login(db, login_in)


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Retrieve current authenticated user profile",
)
async def get_me(
    current_user: Annotated[User, Depends(get_current_active_user)],
) -> UserResponse:
    """Returns safe user profile details for the authenticated active user."""
    return UserResponse.model_validate(current_user)


@router.post(
    "/refresh",
    response_model=TokenResponse,
    summary="Refresh access token using a valid refresh token",
)
async def refresh_tokens(
    refresh_in: TokenRefreshRequest,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> TokenResponse:
    """Validates refresh token and issues a new access/refresh token pair."""
    return await auth_service.refresh_tokens(db, refresh_in)


@router.post(
    "/logout",
    response_model=MessageResponse,
    summary="Revoke refresh token and log out user",
)
async def logout(
    refresh_in: TokenRefreshRequest,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> MessageResponse:
    """Revokes the provided refresh token so it cannot be reused."""
    return await auth_service.logout(db, refresh_in)
