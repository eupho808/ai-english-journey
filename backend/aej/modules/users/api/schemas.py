"""Pydantic schemas for users API."""

import uuid
from datetime import datetime

from pydantic import BaseModel, EmailStr, Field

from aej.modules.users.domain.value_objects import UserRole


class UserRegisterRequest(BaseModel):
    """Request schema for user registration."""

    email: EmailStr
    password: str = Field(min_length=8)


class UserLoginRequest(BaseModel):
    """Request schema for user login."""

    email: EmailStr
    password: str


class TokenRefreshRequest(BaseModel):
    """Request schema for token refresh."""

    refresh_token: str


class TokenLogoutRequest(BaseModel):
    """Request schema for logout."""

    refresh_token: str


class AuthResponse(BaseModel):
    """Response schema for authentication."""

    user_id: uuid.UUID
    email: str
    role: UserRole
    access_token: str
    refresh_token: str
    access_token_expires_at: datetime
    refresh_token_expires_at: datetime


class UserProfileResponse(BaseModel):
    """Response schema for user profile."""

    user_id: uuid.UUID
    email: str
    role: UserRole
    is_active: bool
    is_verified: bool


class MessageResponse(BaseModel):
    """Generic message response."""

    message: str


class ErrorResponse(BaseModel):
    """Error response schema."""

    error: str
    detail: str | None = None
    request_id: str | None = None
