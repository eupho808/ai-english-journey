"""Application layer DTOs for student_model module."""

import uuid
from dataclasses import dataclass


@dataclass(frozen=True)
class CreateStudentModelCommand:
    """Command to create a default student model."""

    user_id: uuid.UUID
    current_level: str = "A1"
    target_level: str = "B2"
    daily_minutes: int = 20


@dataclass(frozen=True)
class UpdateStudentModelCommand:
    """Command to update student model."""

    user_id: uuid.UUID
    current_level: str | None = None
    target_level: str | None = None
    target_exam: str | None = None
    daily_minutes: int | None = None


@dataclass(frozen=True)
class StudentModelResult:
    """Result containing student model data."""

    id: uuid.UUID
    user_id: uuid.UUID
    current_level: str
    target_level: str
    target_exam: str
    native_language: str
    daily_minutes: int
    weak_skill_areas: list[str]
    strong_skill_areas: list[str]
