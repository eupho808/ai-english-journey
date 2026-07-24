"""User repository implementation."""

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from aej.modules.users.domain.entities import User
from aej.modules.users.domain.value_objects import Email, HashedPassword, UserRole
from aej.modules.users.infrastructure.orm_models import UserORM


class SQLAlchemyUserRepository:
    """SQLAlchemy implementation of user repository."""

    def __init__(self, session: AsyncSession) -> None:
        """Initialize with database session."""
        self._session = session

    def _to_domain(self, orm_user: UserORM) -> User:
        """Convert ORM user to domain entity."""
        return User(
            id=orm_user.id,
            email=Email(orm_user.email),
            hashed_password=HashedPassword(orm_user.hashed_password),
            is_active=orm_user.is_active,
            is_verified=orm_user.is_verified,
            role=UserRole(orm_user.role),
            created_at=orm_user.created_at,
            updated_at=orm_user.updated_at,
        )

    def _to_orm(self, user: User) -> UserORM:
        """Convert domain entity to ORM user."""
        return UserORM(
            id=user.id,
            email=str(user.email),
            hashed_password=user.hashed_password.value,
            is_active=user.is_active,
            is_verified=user.is_verified,
            role=user.role.value,
            created_at=user.created_at,
            updated_at=user.updated_at,
        )

    async def get_by_id(self, user_id: uuid.UUID) -> User | None:
        """Get user by ID."""
        result = await self._session.execute(
            select(UserORM).where(UserORM.id == user_id)
        )
        orm_user = result.scalar_one_or_none()
        if orm_user is None:
            return None
        return self._to_domain(orm_user)

    async def get_by_email(self, email: Email) -> User | None:
        """Get user by email."""
        result = await self._session.execute(
            select(UserORM).where(UserORM.email == str(email))
        )
        orm_user = result.scalar_one_or_none()
        if orm_user is None:
            return None
        return self._to_domain(orm_user)

    async def save(self, user: User) -> User:
        """Save user. Creates or updates."""
        existing = await self._session.get(UserORM, user.id)
        if existing:
            existing.email = str(user.email)
            existing.hashed_password = user.hashed_password.value
            existing.is_active = user.is_active
            existing.is_verified = user.is_verified
            existing.role = user.role.value
            existing.updated_at = user.updated_at
        else:
            orm_user = self._to_orm(user)
            self._session.add(orm_user)

        await self._session.flush()
        return user

    async def exists(self, email: Email) -> bool:
        """Check if user with email exists."""
        result = await self._session.execute(
            select(UserORM.id).where(UserORM.email == str(email))
        )
        return result.scalar_one_or_none() is not None
