"""FastAPI routers for student_model module."""

import uuid

from fastapi import APIRouter, Depends, HTTPException, Request, status

from aej.dependencies import get_db_session
from aej.logging_config import get_request_logger
from aej.modules.student_model.api.schemas import (
    StudentModelResponse,
    UpdateStudentModelRequest,
)
from aej.modules.student_model.application.dtos import UpdateStudentModelCommand
from aej.modules.student_model.application.services import (
    GetStudentModelUseCase,
    UpdateStudentModelUseCase,
)
from aej.modules.student_model.domain.exceptions import (
    DailyGoalTooHighError,
    DailyGoalTooLowError,
    InvalidCEFRLevelError,
    StudentModelNotFoundError,
)
from aej.modules.student_model.infrastructure.repositories import (
    SQLAlchemyStudentModelRepository,
)

router = APIRouter(prefix="/student-model", tags=["student-model"])


def _get_repository(session=Depends(get_db_session)) -> SQLAlchemyStudentModelRepository:
    """Provide student model repository."""
    return SQLAlchemyStudentModelRepository(session)


@router.get("/me", response_model=StudentModelResponse)
async def get_my_student_model(
    request: Request,
    repository: SQLAlchemyStudentModelRepository = Depends(_get_repository),
) -> StudentModelResponse:
    """Get current user's student model.

    Note: This is a placeholder endpoint. Proper user identification
    via JWT middleware will be added later.
    """
    logger = get_request_logger(request)
    logger.info("Get student model request")

    # Placeholder: require user_id from query until JWT middleware is ready
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="JWT middleware required for /me endpoint",
    )


@router.get("/{user_id}", response_model=StudentModelResponse)
async def get_student_model_by_user(
    request: Request,
    user_id: uuid.UUID,
    repository: SQLAlchemyStudentModelRepository = Depends(_get_repository),
) -> StudentModelResponse:
    """Get student model by user ID."""
    logger = get_request_logger(request)
    logger.info("Get student model by user", user_id=str(user_id))

    use_case = GetStudentModelUseCase(repository)
    try:
        result = await use_case.execute(user_id)
    except StudentModelNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc

    return StudentModelResponse(
        id=result.id,
        user_id=result.user_id,
        current_level=result.current_level,
        target_level=result.target_level,
        target_exam=result.target_exam,
        native_language=result.native_language,
        daily_minutes=result.daily_minutes,
        weak_skill_areas=result.weak_skill_areas,
        strong_skill_areas=result.strong_skill_areas,
    )


@router.patch("/{user_id}", response_model=StudentModelResponse)
async def update_student_model(
    request: Request,
    user_id: uuid.UUID,
    body: UpdateStudentModelRequest,
    repository: SQLAlchemyStudentModelRepository = Depends(_get_repository),
) -> StudentModelResponse:
    """Update student model."""
    logger = get_request_logger(request)
    logger.info("Update student model request", user_id=str(user_id))

    use_case = UpdateStudentModelUseCase(repository)
    try:
        result = await use_case.execute(
            UpdateStudentModelCommand(
                user_id=user_id,
                current_level=body.current_level,
                target_level=body.target_level,
                target_exam=body.target_exam,
                daily_minutes=body.daily_minutes,
            )
        )
    except StudentModelNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
    except (InvalidCEFRLevelError, DailyGoalTooLowError, DailyGoalTooHighError) as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    return StudentModelResponse(
        id=result.id,
        user_id=result.user_id,
        current_level=result.current_level,
        target_level=result.target_level,
        target_exam=result.target_exam,
        native_language=result.native_language,
        daily_minutes=result.daily_minutes,
        weak_skill_areas=result.weak_skill_areas,
        strong_skill_areas=result.strong_skill_areas,
    )
