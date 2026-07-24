"""Dependency injection composition root."""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from aej.config import Settings, get_settings
from aej.infrastructure.db import AsyncSessionLocal
from aej.modules.users.application.interfaces import (
    PasswordHasher,
    RefreshTokenStore,
    TokenManager,
    UserRepository,
)
from aej.modules.users.application.services import (
    LoginUserUseCase,
    LogoutUserUseCase,
    RefreshTokenUseCase,
    RegisterUserUseCase,
)
from aej.modules.users.infrastructure.jwt_manager import JWTTokenManager
from aej.modules.student_model.application.interfaces import StudentModelRepository
from aej.modules.student_model.application.services import (
    CreateDefaultStudentModelUseCase,
)
from aej.modules.student_model.infrastructure.repositories import (
    SQLAlchemyStudentModelRepository,
)
from aej.modules.users.infrastructure.password_hasher import Argon2PasswordHasher
from aej.modules.users.infrastructure.refresh_token_store import (
    PostgresRefreshTokenStore,
)
from aej.modules.users.infrastructure.repositories import SQLAlchemyUserRepository


@asynccontextmanager
async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """Provide a database session for request lifecycle."""
    session = AsyncSessionLocal()
    try:
        yield session
        await session.commit()
    except Exception:
        await session.rollback()
        raise
    finally:
        await session.close()


async def get_settings_dependency() -> Settings:
    """Provide application settings."""
    return get_settings()


def get_password_hasher() -> PasswordHasher:
    """Provide password hasher."""
    return Argon2PasswordHasher()


def get_token_manager(settings: Settings = Depends(get_settings_dependency)) -> TokenManager:
    """Provide JWT token manager."""
    return JWTTokenManager(settings)


async def get_user_repository(
    session: AsyncSession = Depends(get_db_session),
) -> UserRepository:
    """Provide user repository."""
    return SQLAlchemyUserRepository(session)


async def get_refresh_token_store(
    session: AsyncSession = Depends(get_db_session),
) -> RefreshTokenStore:
    """Provide refresh token store."""
    return PostgresRefreshTokenStore(session)


async def get_student_model_repository(
    session: AsyncSession = Depends(get_db_session),
) -> StudentModelRepository:
    """Provide student model repository."""
    return SQLAlchemyStudentModelRepository(session)


async def get_register_use_case(
    user_repository: UserRepository = Depends(get_user_repository),
    password_hasher: PasswordHasher = Depends(get_password_hasher),
    student_model_repository: StudentModelRepository = Depends(
        get_student_model_repository
    ),
) -> RegisterUserUseCase:
    """Provide register user use case."""
    create_student_model_use_case = CreateDefaultStudentModelUseCase(
        student_model_repository
    )
    return RegisterUserUseCase(
        user_repository,
        password_hasher,
        create_student_model_use_case,
    )


async def get_login_use_case(
    user_repository: UserRepository = Depends(get_user_repository),
    password_hasher: PasswordHasher = Depends(get_password_hasher),
    token_manager: TokenManager = Depends(get_token_manager),
    refresh_token_store: RefreshTokenStore = Depends(get_refresh_token_store),
    settings: Settings = Depends(get_settings_dependency),
) -> LoginUserUseCase:
    """Provide login user use case."""
    return LoginUserUseCase(
        user_repository,
        password_hasher,
        token_manager,
        refresh_token_store,
        settings.access_token_expire_minutes,
        settings.refresh_token_expire_days,
    )


async def get_refresh_use_case(
    user_repository: UserRepository = Depends(get_user_repository),
    token_manager: TokenManager = Depends(get_token_manager),
    refresh_token_store: RefreshTokenStore = Depends(get_refresh_token_store),
    settings: Settings = Depends(get_settings_dependency),
) -> RefreshTokenUseCase:
    """Provide refresh token use case."""
    return RefreshTokenUseCase(
        user_repository,
        token_manager,
        refresh_token_store,
        settings.access_token_expire_minutes,
    )


async def get_logout_use_case(
    token_manager: TokenManager = Depends(get_token_manager),
    refresh_token_store: RefreshTokenStore = Depends(get_refresh_token_store),
) -> LogoutUserUseCase:
    """Provide logout user use case."""
    return LogoutUserUseCase(token_manager, refresh_token_store)


def get_request_id(request: Request) -> str:
    """Extract request ID from request state."""
    return getattr(request.state, "request_id", "unknown")
