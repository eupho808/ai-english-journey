"""Pydantic schemas for student_model API."""

import uuid
from typing import Literal

from pydantic import BaseModel, Field


class StudentModelResponse(BaseModel):
    """Response schema for student model."""

    id: uuid.UUID
    user_id: uuid.UUID
    current_level: Literal["A1", "A2", "B1", "B2", "C1", "C2"]
    target_level: Literal["A1", "A2", "B1", "B2", "C1", "C2"]
    target_exam: Literal["none", "ielts", "toefl", "fce", "cae"]
    native_language: str
    daily_minutes: int
    weak_skill_areas: list[str]
    strong_skill_areas: list[str]


class UpdateStudentModelRequest(BaseModel):
    """Request schema for updating student model."""

    current_level: Literal["A1", "A2", "B1", "B2", "C1", "C2"] | None = None
    target_level: Literal["A1", "A2", "B1", "B2", "C1", "C2"] | None = None
    target_exam: Literal["none", "ielts", "toefl", "fce", "cae"] | None = None
    daily_minutes: int | None = Field(default=None, ge=5, le=120)
