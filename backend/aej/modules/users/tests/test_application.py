"""Tests for users application services."""

import pytest

from aej.modules.student_model.tests.fakes import FakeStudentModelRepository
from aej.modules.users.application.dtos import (
    LoginUserCommand,
    LogoutCommand,
    RefreshTokenCommand,
    RegisterUserCommand,
)
from aej.modules.users.application.services import (
    LoginUserUseCase,
    LogoutUserUseCase,
    RefreshTokenUseCase,
    RegisterUserUseCase,
)
from aej.modules.users.domain.exceptions import (
    InvalidCredentialsError,
    UserAlreadyExistsError,
)
from aej.modules.users.tests.fakes import (
    FakePasswordHasher,
    FakeRefreshTokenStore,
    FakeTokenManager,
    FakeUserRepository,
)


@pytest.fixture
def user_repo():
    """Provide fake user repository."""
    return FakeUserRepository()


@pytest.fixture
def password_hasher():
    """Provide fake password hasher."""
    return FakePasswordHasher()


@pytest.fixture
def token_manager():
    """Provide fake token manager."""
    return FakeTokenManager()


@pytest.fixture
def refresh_store():
    """Provide fake refresh token store."""
    return FakeRefreshTokenStore()


@pytest.fixture
def student_model_repo():
    """Provide fake student model repository."""
    return FakeStudentModelRepository()


@pytest.mark.asyncio
async def test_register_user_success(user_repo, password_hasher, student_model_repo) -> None:
    """User can be registered successfully."""
    use_case = RegisterUserUseCase(
        user_repo,
        password_hasher,
        None,  # Student model creation tested separately
    )

    user = await use_case.execute(
        RegisterUserCommand(email="user@example.com", password="password123")
    )

    assert user is not None
    assert str(user.email) == "user@example.com"
    assert await user_repo.exists(user.email) is True


@pytest.mark.asyncio
async def test_register_user_with_student_model(user_repo, password_hasher, student_model_repo) -> None:
    """User registration creates default student model."""
    from aej.modules.student_model.application.services import (
        CreateDefaultStudentModelUseCase,
    )

    create_student_model = CreateDefaultStudentModelUseCase(student_model_repo)
    use_case = RegisterUserUseCase(
        user_repo,
        password_hasher,
        create_student_model,
    )

    user = await use_case.execute(
        RegisterUserCommand(email="user@example.com", password="password123")
    )

    assert await student_model_repo.exists_for_user(user.id) is True


@pytest.mark.asyncio
async def test_register_user_duplicate_email(user_repo, password_hasher) -> None:
    """Cannot register user with duplicate email."""
    use_case = RegisterUserUseCase(user_repo, password_hasher)
    await use_case.execute(
        RegisterUserCommand(email="user@example.com", password="password123")
    )

    with pytest.raises(UserAlreadyExistsError):
        await use_case.execute(
            RegisterUserCommand(email="user@example.com", password="password123")
        )


@pytest.mark.asyncio
async def test_login_user_success(user_repo, password_hasher, token_manager, refresh_store) -> None:
    """User can log in with valid credentials."""
    register_use_case = RegisterUserUseCase(user_repo, password_hasher)
    registered = await register_use_case.execute(
        RegisterUserCommand(email="user@example.com", password="password123")
    )

    login_use_case = LoginUserUseCase(
        user_repo,
        password_hasher,
        token_manager,
        refresh_store,
        access_token_ttl_minutes=15,
        refresh_token_ttl_days=30,
    )
    result = await login_use_case.execute(
        LoginUserCommand(email="user@example.com", password="password123")
    )

    assert result.user_id == registered.id
    assert result.access_token.startswith("access_token_")
    assert result.refresh_token is not None


@pytest.mark.asyncio
async def test_login_user_wrong_password(user_repo, password_hasher, token_manager, refresh_store) -> None:
    """Login with wrong password raises error."""
    register_use_case = RegisterUserUseCase(user_repo, password_hasher)
    await register_use_case.execute(
        RegisterUserCommand(email="user@example.com", password="password123")
    )

    login_use_case = LoginUserUseCase(
        user_repo,
        password_hasher,
        token_manager,
        refresh_store,
        access_token_ttl_minutes=15,
        refresh_token_ttl_days=30,
    )

    with pytest.raises(InvalidCredentialsError):
        await login_use_case.execute(
            LoginUserCommand(email="user@example.com", password="wrongpassword")
        )


@pytest.mark.asyncio
async def test_refresh_token_success(user_repo, password_hasher, token_manager, refresh_store) -> None:
    """Access token can be refreshed with valid refresh token."""
    register_use_case = RegisterUserUseCase(user_repo, password_hasher)
    registered = await register_use_case.execute(
        RegisterUserCommand(email="user@example.com", password="password123")
    )

    login_use_case = LoginUserUseCase(
        user_repo,
        password_hasher,
        token_manager,
        refresh_store,
        access_token_ttl_minutes=15,
        refresh_token_ttl_days=30,
    )
    login_result = await login_use_case.execute(
        LoginUserCommand(email="user@example.com", password="password123")
    )

    refresh_use_case = RefreshTokenUseCase(
        user_repo,
        token_manager,
        refresh_store,
        access_token_ttl_minutes=15,
    )
    refreshed = await refresh_use_case.execute(
        RefreshTokenCommand(refresh_token=login_result.refresh_token)
    )

    assert refreshed.user_id == registered.id
    assert refreshed.access_token != login_result.access_token
    assert refreshed.refresh_token != login_result.refresh_token


@pytest.mark.asyncio
async def test_logout_success(user_repo, password_hasher, token_manager, refresh_store) -> None:
    """User can log out and refresh token is revoked."""
    register_use_case = RegisterUserUseCase(user_repo, password_hasher)
    await register_use_case.execute(
        RegisterUserCommand(email="user@example.com", password="password123")
    )

    login_use_case = LoginUserUseCase(
        user_repo,
        password_hasher,
        token_manager,
        refresh_store,
        access_token_ttl_minutes=15,
        refresh_token_ttl_days=30,
    )
    login_result = await login_use_case.execute(
        LoginUserCommand(email="user@example.com", password="password123")
    )

    logout_use_case = LogoutUserUseCase(token_manager, refresh_store)
    result = await logout_use_case.execute(
        LogoutCommand(refresh_token=login_result.refresh_token)
    )

    assert result.success is True
