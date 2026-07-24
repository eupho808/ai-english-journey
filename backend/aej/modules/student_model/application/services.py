"""Application services (use cases) for student_model module."""

import uuid

from aej.modules.student_model.application.dtos import (
    CreateStudentModelCommand,
    StudentModelResult,
    UpdateStudentModelCommand,
)
from aej.modules.student_model.application.interfaces import StudentModelRepository
from aej.modules.student_model.domain.entities import StudentModel
from aej.modules.student_model.domain.exceptions import (
    InvalidCEFRLevelError,
    StudentModelNotFoundError,
)
from aej.modules.student_model.domain.value_objects import (
    CEFRLevel,
    LearningGoal,
    TargetExam,
)


def _to_result(student_model: StudentModel) -> StudentModelResult:
    """Convert domain entity to result DTO."""
    return StudentModelResult(
        id=student_model.id,
        user_id=student_model.user_id,
        current_level=student_model.current_level.value,
        target_level=student_model.target_level.value,
        target_exam=student_model.target_exam.value,
        native_language=student_model.native_language,
        daily_minutes=student_model.learning_goal.daily_minutes,
        weak_skill_areas=[skill.value for skill in student_model.weak_skill_areas],
        strong_skill_areas=[skill.value for skill in student_model.strong_skill_areas],
    )


class CreateDefaultStudentModelUseCase:
    """Use case for creating default student model on registration."""

    def __init__(self, repository: StudentModelRepository) -> None:
        """Initialize use case."""
        self._repository = repository

    async def execute(self, command: CreateStudentModelCommand) -> StudentModelResult:
        """Create default student model for user."""
        if await self._repository.exists_for_user(command.user_id):
            existing = await self._repository.get_by_user_id(command.user_id)
            if existing:
                return _to_result(existing)

        student_model = StudentModel.create_default(
            user_id=command.user_id,
            current_level=command.current_level,
            target_level=command.target_level,
            daily_minutes=command.daily_minutes,
        )
        saved = await self._repository.save(student_model)
        return _to_result(saved)


class GetStudentModelUseCase:
    """Use case for retrieving student model."""

    def __init__(self, repository: StudentModelRepository) -> None:
        """Initialize use case."""
        self._repository = repository

    async def execute(self, user_id: uuid.UUID) -> StudentModelResult:
        """Get student model by user ID."""
        student_model = await self._repository.get_by_user_id(user_id)
        if student_model is None:
            raise StudentModelNotFoundError(
                f"Student model not found for user {user_id}"
            )
        return _to_result(student_model)


class UpdateStudentModelUseCase:
    """Use case for updating student model."""

    def __init__(self, repository: StudentModelRepository) -> None:
        """Initialize use case."""
        self._repository = repository

    async def execute(self, command: UpdateStudentModelCommand) -> StudentModelResult:
        """Update student model."""
        student_model = await self._repository.get_by_user_id(command.user_id)
        if student_model is None:
            raise StudentModelNotFoundError(
                f"Student model not found for user {command.user_id}"
            )

        if command.current_level is not None:
            student_model.update_level(CEFRLevel.from_string(command.current_level))

        if command.target_level is not None or command.target_exam is not None:
            target_level = student_model.target_level
            if command.target_level is not None:
                target_level = CEFRLevel.from_string(command.target_level)
            target_exam = student_model.target_exam
            if command.target_exam is not None:
                target_exam = TargetExam.from_string(command.target_exam)
            student_model.update_target(target_level, target_exam)

        if command.daily_minutes is not None:
            student_model.update_daily_goal(LearningGoal(command.daily_minutes))

        saved = await self._repository.save(student_model)
        return _to_result(saved)
