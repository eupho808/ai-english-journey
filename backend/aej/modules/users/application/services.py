"""Application services (use cases) for users module."""

import hashlib
import uuid
from datetime import datetime, timedelta, timezone

from aej.modules.student_model.application.dtos import CreateStudentModelCommand
from aej.modules.student_model.application.services import (
    CreateDefaultStudentModelUseCase,
)
from aej.modules.users.application.dtos import (
    AuthResult,
    LoginUserCommand,
    LogoutCommand,
    OperationResult,
    RefreshTokenCommand,
    RegisterUserCommand,
)
from aej.modules.users.application.interfaces import (
    PasswordHasher,
    RefreshTokenStore,
    TokenManager,
    TokenType,
    UserRepository,
)
from aej.modules.users.domain.entities import User
from aej.modules.users.domain.exceptions import (
    InvalidCredentialsError,
    InvalidEmailError,
    InvalidPasswordError,
    UserAlreadyExistsError,
)
from aej.modules.users.domain.value_objects import (
    Email,
    HashedPassword,
    validate_plain_password,
)

REFRESH_TOKEN_LENGTH_BYTES = 64


def generate_refresh_token() -> str:
    """Generate a cryptographically secure refresh token."""
    return uuid.uuid4().hex + uuid.uuid4().hex


def hash_refresh_token(token: str) -> str:
    """Hash refresh token for storage."""
    return hashlib.sha256(token.encode()).hexdigest()


class RegisterUserUseCase:
    """Use case for registering a new user."""

    def __init__(
        self,
        user_repository: UserRepository,
        password_hasher: PasswordHasher,
        create_student_model_use_case: CreateDefaultStudentModelUseCase | None = None,
    ) -> None:
        """Initialize use case."""
        self._user_repository = user_repository
        self._password_hasher = password_hasher
        self._create_student_model_use_case = create_student_model_use_case

    async def execute(self, command: RegisterUserCommand) -> User:
        """Register a new user."""
        try:
            email = Email(command.email)
        except InvalidEmailError as exc:
            raise InvalidEmailError(f"Invalid email: {command.email}") from exc

        try:
            validate_plain_password(command.password)
        except InvalidPasswordError as exc:
            raise InvalidPasswordError("Password does not meet requirements") from exc

        if await self._user_repository.exists(email):
            raise UserAlreadyExistsError(f"User with email {email} already exists")

        hashed_password = HashedPassword(
            self._password_hasher.hash(command.password)
        )
        user = User(email=email, hashed_password=hashed_password)

        saved_user = await self._user_repository.save(user)

        if self._create_student_model_use_case is not None:
            await self._create_student_model_use_case.execute(
                CreateStudentModelCommand(user_id=saved_user.id)
            )

        return saved_user


class LoginUserUseCase:
    """Use case for logging in a user."""

    def __init__(
        self,
        user_repository: UserRepository,
        password_hasher: PasswordHasher,
        token_manager: TokenManager,
        refresh_token_store: RefreshTokenStore,
        access_token_ttl_minutes: int,
        refresh_token_ttl_days: int,
    ) -> None:
        """Initialize use case."""
        self._user_repository = user_repository
        self._password_hasher = password_hasher
        self._token_manager = token_manager
        self._refresh_token_store = refresh_token_store
        self._access_token_ttl_minutes = access_token_ttl_minutes
        self._refresh_token_ttl_days = refresh_token_ttl_days

    async def execute(self, command: LoginUserCommand) -> AuthResult:
        """Log in a user and return tokens."""
        try:
            email = Email(command.email)
        except InvalidEmailError as exc:
            raise InvalidCredentialsError("Invalid email or password") from exc

        user = await self._user_repository.get_by_email(email)
        if user is None:
            raise InvalidCredentialsError("Invalid email or password")

        user.ensure_active()

        if not self._password_hasher.verify(
            command.password, user.hashed_password.value
        ):
            raise InvalidCredentialsError("Invalid email or password")

        return await self._create_auth_result(user)

    async def _create_auth_result(self, user: User) -> AuthResult:
        """Create tokens and persist refresh token."""
        access_token = self._token_manager.create_token(
            user.id,
            TokenType.ACCESS,
            self._access_token_ttl_minutes,
        )
        refresh_token = generate_refresh_token()
        refresh_token_hash = hash_refresh_token(refresh_token)
        now = datetime.now(timezone.utc)
        refresh_expires_at = now + timedelta(days=self._refresh_token_ttl_days)

        await self._refresh_token_store.save(
            user_id=user.id,
            token_hash=refresh_token_hash,
            expires_at=refresh_expires_at,
        )

        return AuthResult(
            user_id=user.id,
            email=str(user.email),
            role=user.role,
            access_token=access_token,
            refresh_token=refresh_token,
            access_token_expires_at=now
            + timedelta(minutes=self._access_token_ttl_minutes),
            refresh_token_expires_at=refresh_expires_at,
        )


class RefreshTokenUseCase:
    """Use case for refreshing access token."""

    def __init__(
        self,
        user_repository: UserRepository,
        token_manager: TokenManager,
        refresh_token_store: RefreshTokenStore,
        access_token_ttl_minutes: int,
    ) -> None:
        """Initialize use case."""
        self._user_repository = user_repository
        self._token_manager = token_manager
        self._refresh_token_store = refresh_token_store
        self._access_token_ttl_minutes = access_token_ttl_minutes

    async def execute(self, command: RefreshTokenCommand) -> AuthResult:
        """Refresh access token using refresh token."""
        user_id = self._token_manager.verify_token(
            command.refresh_token, TokenType.REFRESH
        )
        refresh_token_hash = hash_refresh_token(command.refresh_token)

        if not await self._refresh_token_store.exists(refresh_token_hash):
            raise InvalidCredentialsError("Invalid refresh token")

        user = await self._user_repository.get_by_id(user_id)
        if user is None:
            raise InvalidCredentialsError("User not found")

        user.ensure_active()

        await self._refresh_token_store.revoke(refresh_token_hash)

        access_token = self._token_manager.create_token(
            user.id,
            TokenType.ACCESS,
            self._access_token_ttl_minutes,
        )
        new_refresh_token = generate_refresh_token()
        new_refresh_token_hash = hash_refresh_token(new_refresh_token)
        now = datetime.now(timezone.utc)
        refresh_expires_at = now + timedelta(days=30)

        await self._refresh_token_store.save(
            user_id=user.id,
            token_hash=new_refresh_token_hash,
            expires_at=refresh_expires_at,
        )

        return AuthResult(
            user_id=user.id,
            email=str(user.email),
            role=user.role,
            access_token=access_token,
            refresh_token=new_refresh_token,
            access_token_expires_at=now
            + timedelta(minutes=self._access_token_ttl_minutes),
            refresh_token_expires_at=refresh_expires_at,
        )


class LogoutUserUseCase:
    """Use case for logging out a user."""

    def __init__(
        self,
        token_manager: TokenManager,
        refresh_token_store: RefreshTokenStore,
    ) -> None:
        """Initialize use case."""
        self._token_manager = token_manager
        self._refresh_token_store = refresh_token_store

    async def execute(self, command: LogoutCommand) -> OperationResult:
        """Log out a user by revoking refresh token."""
        try:
            self._token_manager.verify_token(command.refresh_token, TokenType.REFRESH)
        except ValueError:
            return OperationResult(success=False, message="Invalid refresh token")

        refresh_token_hash = hash_refresh_token(command.refresh_token)
        await self._refresh_token_store.revoke(refresh_token_hash)

        return OperationResult(success=True, message="Logged out successfully")
