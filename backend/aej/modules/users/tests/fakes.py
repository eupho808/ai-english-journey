"""Fake implementations for users application tests."""

import uuid
from datetime import datetime, timedelta, timezone
from typing import Any

from aej.modules.users.application.interfaces import (
    PasswordHasher,
    RefreshTokenStore,
    TokenManager,
    UserRepository,
)
from aej.modules.users.domain.entities import User
from aej.modules.users.domain.value_objects import Email


class FakePasswordHasher(PasswordHasher):
    """Fake password hasher for tests."""

    def __init__(self) -> None:
        """Initialize fake hasher."""
        self._stored: dict[str, str] = {}

    def hash(self, plain_password: str) -> str:
        """Return fake hash."""
        hashed = f"hashed:{plain_password}"
        self._stored[hashed] = plain_password
        return hashed

    def verify(self, plain_password: str, hashed_password: str) -> bool:
        """Verify fake hash."""
        return self._stored.get(hashed_password) == plain_password


class FakeTokenManager(TokenManager):
    """Fake token manager for tests."""

    def __init__(self) -> None:
        """Initialize fake token manager."""
        self._tokens: dict[tuple[str, str], uuid.UUID] = {}
        self._counter = 0

    def create_token(
        self,
        user_id: uuid.UUID,
        token_type: str,
        expires_delta_minutes: int | None = None,
    ) -> str:
        """Create fake token."""
        self._counter += 1
        token = f"{token_type}_token_{self._counter}"
        self._tokens[(token, token_type)] = user_id
        return token

    def verify_token(self, token: str, token_type: str) -> uuid.UUID:
        """Verify fake token."""
        key = (token, token_type)
        if key not in self._tokens:
            raise ValueError("Invalid token")
        return self._tokens[key]

    def register_token(self, token: str, token_type: str, user_id: uuid.UUID) -> None:
        """Register a token manually for tests."""
        self._tokens[(token, token_type)] = user_id


class FakeRefreshTokenStore(RefreshTokenStore):
    """Fake refresh token store for tests."""

    def __init__(self) -> None:
        """Initialize fake store."""
        self._tokens: dict[str, dict[str, Any]] = {}

    async def save(
        self,
        user_id: uuid.UUID,
        token_hash: str,
        expires_at: datetime,
    ) -> None:
        """Save token hash."""
        self._tokens[token_hash] = {
            "user_id": user_id,
            "expires_at": expires_at,
        }

    async def exists(self, token_hash: str) -> bool:
        """Check token exists and not expired."""
        if token_hash not in self._tokens:
            return False
        return self._tokens[token_hash]["expires_at"] > datetime.now(timezone.utc)

    async def revoke(self, token_hash: str) -> None:
        """Revoke token."""
        self._tokens.pop(token_hash, None)

    async def revoke_all_for_user(self, user_id: uuid.UUID) -> None:
        """Revoke all tokens for user."""
        to_revoke = [
            token_hash
            for token_hash, data in self._tokens.items()
            if data["user_id"] == user_id
        ]
        for token_hash in to_revoke:
            self._tokens.pop(token_hash, None)


class FakeUserRepository(UserRepository):
    """Fake user repository for tests."""

    def __init__(self) -> None:
        """Initialize fake repository."""
        self._users: dict[uuid.UUID, User] = {}

    async def get_by_id(self, user_id: uuid.UUID) -> User | None:
        """Get user by ID."""
        return self._users.get(user_id)

    async def get_by_email(self, email: Email) -> User | None:
        """Get user by email."""
        for user in self._users.values():
            if str(user.email) == str(email):
                return user
        return None

    async def save(self, user: User) -> User:
        """Save user."""
        self._users[user.id] = user
        return user

    async def exists(self, email: Email) -> bool:
        """Check user exists."""
        return any(str(user.email) == str(email) for user in self._users.values())
