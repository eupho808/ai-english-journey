"""Fake implementations for student model tests."""

import uuid

from aej.modules.student_model.application.interfaces import StudentModelRepository
from aej.modules.student_model.domain.entities import StudentModel


class FakeStudentModelRepository(StudentModelRepository):
    """Fake student model repository for tests."""

    def __init__(self) -> None:
        """Initialize fake repository."""
        self._models: dict[uuid.UUID, StudentModel] = {}

    async def get_by_user_id(self, user_id: uuid.UUID) -> StudentModel | None:
        """Get student model by user ID."""
        return self._models.get(user_id)

    async def get_by_id(self, student_model_id: uuid.UUID) -> StudentModel | None:
        """Get student model by ID."""
        for model in self._models.values():
            if model.id == student_model_id:
                return model
        return None

    async def save(self, student_model: StudentModel) -> StudentModel:
        """Save student model."""
        self._models[student_model.user_id] = student_model
        return student_model

    async def exists_for_user(self, user_id: uuid.UUID) -> bool:
        """Check if student model exists for user."""
        return user_id in self._models
