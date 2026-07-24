"""Application layer interfaces for users module."""

import uuid
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Protocol

from aej.modules.users.domain.entities import User
from aej.modules.users.domain.value_objects import Email


class PasswordHasher(Protocol):
    """Interface for password hashing."""

    def hash(self, plain_password: str) -> str:
        """Hash a plain password."""
        ...

    def verify(self, plain_password: str, hashed_password: str) -> bool:
        """Verify plain password against hash."""
        ...


class TokenType:
    """Token types."""

    ACCESS = "access"
    REFRESH = "refresh"


class TokenManager(Protocol):
    """Interface for JWT token management."""

    def create_token(
        self,
        user_id: uuid.UUID,
        token_type: str,
        expires_delta_minutes: int | None = None,
    ) -> str:
        """Create a JWT token."""
        ...

    def verify_token(self, token: str, token_type: str) -> uuid.UUID:
        """Verify a JWT token and return user_id."""
        ...


class RefreshTokenStore(Protocol):
    """Interface for refresh token storage."""

    async def save(
        self,
        user_id: uuid.UUID,
        token_hash: str,
        expires_at: datetime,
    ) -> None:
        """Save a refresh token hash."""
        ...

    async def exists(self, token_hash: str) -> bool:
        """Check if refresh token exists."""
        ...

    async def revoke(self, token_hash: str) -> None:
        """Revoke a refresh token."""
        ...

    async def revoke_all_for_user(self, user_id: uuid.UUID) -> None:
        """Revoke all refresh tokens for a user."""
        ...


class UserRepository(ABC):
    """Abstract repository for user persistence."""

    @abstractmethod
    async def get_by_id(self, user_id: uuid.UUID) -> User | None:
        """Get user by ID."""
        ...

    @abstractmethod
    async def get_by_email(self, email: Email) -> User | None:
        """Get user by email."""
        ...

    @abstractmethod
    async def save(self, user: User) -> User:
        """Save user. Creates or updates."""
        ...

    @abstractmethod
    async def exists(self, email: Email) -> bool:
        """Check if user with email exists."""
        ...
