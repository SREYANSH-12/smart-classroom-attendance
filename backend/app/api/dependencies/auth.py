import uuid
from typing import Annotated, Callable
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.exceptions import ForbiddenException, UnauthorizedException
from app.core.security import decode_jwt_token
from app.models.user import User, UserRole
from app.repositories.user_repository import user_repository

security_scheme = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(security_scheme)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> User:
    """Extracts JWT Bearer token from header and returns the authenticated user."""
    if not credentials or not credentials.credentials:
        raise UnauthorizedException("Authentication token is missing.")

    token = credentials.credentials
    payload = decode_jwt_token(token, expected_type="access")

    user_id_str = payload.get("sub")
    if not user_id_str:
        raise UnauthorizedException("Invalid token payload.")

    try:
        user_id = uuid.UUID(user_id_str)
    except ValueError:
        raise UnauthorizedException("Invalid user ID in token.")

    user = await user_repository.get_by_id(db, user_id)
    if not user:
        raise UnauthorizedException("User not found.")

    return user


async def get_current_active_user(
    current_user: Annotated[User, Depends(get_current_user)],
) -> User:
    """Verifies that the authenticated user account is active."""
    if not current_user.is_active:
        raise UnauthorizedException("User account is inactive.")
    return current_user


def require_roles(allowed_roles: list[UserRole]) -> Callable:
    """Dependency factory enforcing role-based access control (RBAC)."""

    async def role_checker(
        current_user: Annotated[User, Depends(get_current_active_user)],
    ) -> User:
        if current_user.role not in allowed_roles:
            raise ForbiddenException(
                f"Insufficient permissions. Required role: {[r.value for r in allowed_roles]}"
            )
        return current_user

    return role_checker


# Reusable authorization dependency shortcuts
require_authenticated_user = get_current_active_user
require_super_admin = require_roles([UserRole.SUPER_ADMIN])
require_admin = require_roles([UserRole.ADMIN, UserRole.SUPER_ADMIN])
require_teacher = require_roles([UserRole.TEACHER, UserRole.ADMIN, UserRole.SUPER_ADMIN])
