import uuid
from datetime import datetime
from pydantic import BaseModel, EmailStr, Field

from app.models.user import UserRole


class UserRegisterRequest(BaseModel):
    email: EmailStr = Field(description="User email address")
    password: str = Field(min_length=8, description="Password (minimum 8 characters)")
    full_name: str = Field(min_length=2, max_length=150, description="User full name")
    role: UserRole = Field(default=UserRole.TEACHER, description="Assigned role: TEACHER | ADMIN | SUPER_ADMIN")


class UserLoginRequest(BaseModel):
    email: EmailStr = Field(description="Registered user email")
    password: str = Field(description="User password")


class TokenRefreshRequest(BaseModel):
    refresh_token: str = Field(description="JWT Refresh Token")


class UserResponse(BaseModel):
    id: uuid.UUID
    email: EmailStr
    full_name: str
    role: UserRole
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserResponse


class MessageResponse(BaseModel):
    message: str
