"""FastAPI routers for users module."""

from fastapi import APIRouter, Depends, HTTPException, Request, status

from aej.dependencies import (
    get_login_use_case,
    get_logout_use_case,
    get_refresh_use_case,
    get_register_use_case,
)
from aej.logging_config import get_request_logger
from aej.modules.users.api.schemas import (
    AuthResponse,
    ErrorResponse,
    MessageResponse,
    TokenLogoutRequest,
    TokenRefreshRequest,
    UserLoginRequest,
    UserProfileResponse,
    UserRegisterRequest,
)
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
    InvalidEmailError,
    InvalidPasswordError,
    UserAlreadyExistsError,
)

router = APIRouter(prefix="/auth", tags=["auth"])


def _handle_auth_error(exc: Exception, request: Request) -> HTTPException:
    """Convert domain exceptions to HTTP responses."""
    logger = get_request_logger(request)
    logger.warning("Authentication failed", error=str(exc))

    if isinstance(exc, (InvalidEmailError, InvalidPasswordError)):
        status_code = status.HTTP_400_BAD_REQUEST
    elif isinstance(exc, UserAlreadyExistsError):
        status_code = status.HTTP_409_CONFLICT
    elif isinstance(exc, InvalidCredentialsError):
        status_code = status.HTTP_401_UNAUTHORIZED
    else:
        status_code = status.HTTP_400_BAD_REQUEST

    return HTTPException(
        status_code=status_code,
        detail=str(exc),
    )


@router.post(
    "/register",
    response_model=AuthResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        400: {"model": ErrorResponse},
        409: {"model": ErrorResponse},
    },
)
async def register(
    request: Request,
    body: UserRegisterRequest,
    use_case: RegisterUserUseCase = Depends(get_register_use_case),
) -> AuthResponse:
    """Register a new user."""
    logger = get_request_logger(request)
    logger.info("User registration attempt", email=body.email)

    try:
        user = await use_case.execute(
            RegisterUserCommand(email=body.email, password=body.password)
        )
    except (InvalidEmailError, InvalidPasswordError, UserAlreadyExistsError) as exc:
        raise _handle_auth_error(exc, request) from exc

    logger.info("User registered successfully", user_id=str(user.id))
    return AuthResponse(
        user_id=user.id,
        email=str(user.email),
        role=user.role,
        access_token="",
        refresh_token="",
        access_token_expires_at=user.created_at,
        refresh_token_expires_at=user.created_at,
    )


@router.post(
    "/login",
    response_model=AuthResponse,
    responses={
        401: {"model": ErrorResponse},
    },
)
async def login(
    request: Request,
    body: UserLoginRequest,
    use_case: LoginUserUseCase = Depends(get_login_use_case),
) -> AuthResponse:
    """Log in a user."""
    logger = get_request_logger(request)
    logger.info("User login attempt", email=body.email)

    try:
        result = await use_case.execute(
            LoginUserCommand(email=body.email, password=body.password)
        )
    except InvalidCredentialsError as exc:
        raise _handle_auth_error(exc, request) from exc

    logger.info("User logged in successfully", user_id=str(result.user_id))
    return AuthResponse(
        user_id=result.user_id,
        email=result.email,
        role=result.role,
        access_token=result.access_token,
        refresh_token=result.refresh_token,
        access_token_expires_at=result.access_token_expires_at,
        refresh_token_expires_at=result.refresh_token_expires_at,
    )


@router.post(
    "/refresh",
    response_model=AuthResponse,
    responses={
        401: {"model": ErrorResponse},
    },
)
async def refresh(
    request: Request,
    body: TokenRefreshRequest,
    use_case: RefreshTokenUseCase = Depends(get_refresh_use_case),
) -> AuthResponse:
    """Refresh access token."""
    logger = get_request_logger(request)
    logger.info("Token refresh attempt")

    try:
        result = await use_case.execute(
            RefreshTokenCommand(refresh_token=body.refresh_token)
        )
    except (InvalidCredentialsError, ValueError) as exc:
        raise _handle_auth_error(exc, request) from exc

    logger.info("Token refreshed successfully", user_id=str(result.user_id))
    return AuthResponse(
        user_id=result.user_id,
        email=result.email,
        role=result.role,
        access_token=result.access_token,
        refresh_token=result.refresh_token,
        access_token_expires_at=result.access_token_expires_at,
        refresh_token_expires_at=result.refresh_token_expires_at,
    )


@router.post(
    "/logout",
    response_model=MessageResponse,
    responses={
        400: {"model": ErrorResponse},
    },
)
async def logout(
    request: Request,
    body: TokenLogoutRequest,
    use_case: LogoutUserUseCase = Depends(get_logout_use_case),
) -> MessageResponse:
    """Log out a user."""
    logger = get_request_logger(request)
    logger.info("Logout attempt")

    result = await use_case.execute(LogoutCommand(refresh_token=body.refresh_token))

    if not result.success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result.message or "Logout failed",
        )

    logger.info("User logged out successfully")
    return MessageResponse(message=result.message or "Logged out successfully")


@router.get(
    "/me",
    response_model=UserProfileResponse,
    responses={
        501: {
            "description": "Not implemented yet. JWT middleware required.",
        },
    },
)
async def get_current_user() -> UserProfileResponse:
    """Get current user profile.

    Note: This endpoint is intentionally not implemented.
    It requires JWT authentication middleware (Task after Phase 0).
    """
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="JWT middleware required for /me endpoint",
    )
