"""Application layer DTOs for users module."""

import uuid
from dataclasses import dataclass
from datetime import datetime

from aej.modules.users.domain.value_objects import UserRole


@dataclass(frozen=True)
class RegisterUserCommand:
    """Command to register a new user."""

    email: str
    password: str


@dataclass(frozen=True)
class LoginUserCommand:
    """Command to log in a user."""

    email: str
    password: str


@dataclass(frozen=True)
class RefreshTokenCommand:
    """Command to refresh access token."""

    refresh_token: str


@dataclass(frozen=True)
class LogoutCommand:
    """Command to log out a user."""

    refresh_token: str


@dataclass(frozen=True)
class AuthResult:
    """Result of successful authentication."""

    user_id: uuid.UUID
    email: str
    role: UserRole
    access_token: str
    refresh_token: str
    access_token_expires_at: datetime
    refresh_token_expires_at: datetime


@dataclass(frozen=True)
class UserProfileResult:
    """Result containing public user profile."""

    user_id: uuid.UUID
    email: str
    role: UserRole
    is_active: bool
    is_verified: bool


@dataclass
class OperationResult:
    """Generic operation result for simple success/failure cases."""

    success: bool
    message: str | None = None
