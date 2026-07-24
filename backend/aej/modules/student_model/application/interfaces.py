"""Application layer interfaces for student_model module."""

import uuid
from abc import ABC, abstractmethod

from aej.modules.student_model.domain.entities import StudentModel


class StudentModelRepository(ABC):
    """Abstract repository for student model persistence."""

    @abstractmethod
    async def get_by_user_id(self, user_id: uuid.UUID) -> StudentModel | None:
        """Get student model by user ID."""
        ...

    @abstractmethod
    async def get_by_id(self, student_model_id: uuid.UUID) -> StudentModel | None:
        """Get student model by ID."""
        ...

    @abstractmethod
    async def save(self, student_model: StudentModel) -> StudentModel:
        """Save student model. Creates or updates."""
        ...

    @abstractmethod
    async def exists_for_user(self, user_id: uuid.UUID) -> bool:
        """Check if student model exists for user."""
        ...
