"""Tests for student model domain."""

import uuid

import pytest

from aej.modules.student_model.domain.entities import StudentModel
from aej.modules.student_model.domain.exceptions import (
    DailyGoalTooHighError,
    DailyGoalTooLowError,
    InvalidCEFRLevelError,
)
from aej.modules.student_model.domain.value_objects import CEFRLevel, LearningGoal, TargetExam


def test_create_default_student_model() -> None:
    """Default student model is created with expected values."""
    user_id = uuid.uuid4()
    model = StudentModel.create_default(user_id)

    assert model.user_id == user_id
    assert model.current_level == CEFRLevel.A1
    assert model.target_level == CEFRLevel.B2
    assert model.learning_goal.daily_minutes == 20
    assert model.target_exam == TargetExam.NONE


def test_update_level() -> None:
    """Student model level can be updated."""
    model = StudentModel.create_default(uuid.uuid4())
    model.update_level(CEFRLevel.A2)
    assert model.current_level == CEFRLevel.A2


def test_update_target() -> None:
    """Student model target can be updated."""
    model = StudentModel.create_default(uuid.uuid4())
    model.update_target(CEFRLevel.C1, TargetExam.IELTS)
    assert model.target_level == CEFRLevel.C1
    assert model.target_exam == TargetExam.IELTS


def test_invalid_cefr_level() -> None:
    """Invalid CEFR level raises error."""
    with pytest.raises(InvalidCEFRLevelError):
        CEFRLevel.from_string("Z9")


def test_daily_goal_too_low() -> None:
    """Daily goal below minimum raises error."""
    with pytest.raises(DailyGoalTooLowError):
        LearningGoal(1)


def test_daily_goal_too_high() -> None:
    """Daily goal above maximum raises error."""
    with pytest.raises(DailyGoalTooHighError):
        LearningGoal(200)
