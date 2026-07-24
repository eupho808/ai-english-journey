"""Refresh token store implementation using PostgreSQL."""

import hashlib
import uuid
from datetime import datetime

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from aej.modules.users.application.interfaces import RefreshTokenStore
from aej.modules.users.infrastructure.orm_models import RefreshTokenORM


class PostgresRefreshTokenStore(RefreshTokenStore):
    """PostgreSQL-based refresh token store."""

    def __init__(self, session: AsyncSession) -> None:
        """Initialize with database session."""
        self._session = session

    def _hash_token(self, token: str) -> str:
        """Hash raw refresh token using SHA-256."""
        return hashlib.sha256(token.encode()).hexdigest()

    async def save(
        self,
        user_id: uuid.UUID,
        token_hash: str,
        expires_at: datetime,
    ) -> None:
        """Save a refresh token hash."""
        orm_token = RefreshTokenORM(
            user_id=user_id,
            token_hash=token_hash,
            expires_at=expires_at,
        )
        self._session.add(orm_token)
        await self._session.flush()

    async def exists(self, token_hash: str) -> bool:
        """Check if refresh token exists and is not expired."""
        result = await self._session.execute(
            select(RefreshTokenORM).where(
                RefreshTokenORM.token_hash == token_hash,
                RefreshTokenORM.expires_at > datetime.utcnow(),
            )
        )
        return result.scalar_one_or_none() is not None

    async def revoke(self, token_hash: str) -> None:
        """Revoke a refresh token."""
        await self._session.execute(
            delete(RefreshTokenORM).where(RefreshTokenORM.token_hash == token_hash)
        )
        await self._session.flush()

    async def revoke_all_for_user(self, user_id: uuid.UUID) -> None:
        """Revoke all refresh tokens for a user."""
        await self._session.execute(
            delete(RefreshTokenORM).where(RefreshTokenORM.user_id == user_id)
        )
        await self._session.flush()


__all__ = ["PostgresRefreshTokenStore", "RefreshTokenStore"]
