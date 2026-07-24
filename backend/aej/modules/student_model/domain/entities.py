"""Domain entities for student_model module."""

import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone

from aej.modules.student_model.domain.value_objects import (
    CEFRLevel,
    LearningGoal,
    SkillArea,
    TargetExam,
)


@dataclass
class StudentModel:
    """Digital model of a language learner."""

    user_id: uuid.UUID
    current_level: CEFRLevel
    target_level: CEFRLevel
    learning_goal: LearningGoal
    id: uuid.UUID = field(default_factory=uuid.uuid4)
    target_exam: TargetExam = TargetExam.NONE
    native_language: str = "ru"
    weak_skill_areas: list[SkillArea] = field(default_factory=list)
    strong_skill_areas: list[SkillArea] = field(default_factory=list)
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    @classmethod
    def create_default(
        cls,
        user_id: uuid.UUID,
        current_level: str = "A1",
        target_level: str = "B2",
        daily_minutes: int = 20,
    ) -> "StudentModel":
        """Create a default student model for a new user."""
        return cls(
            user_id=user_id,
            current_level=CEFRLevel.from_string(current_level),
            target_level=CEFRLevel.from_string(target_level),
            learning_goal=LearningGoal(daily_minutes=daily_minutes),
        )

    def update_level(self, new_level: CEFRLevel) -> None:
        """Update current CEFR level."""
        self.current_level = new_level
        self._touch()

    def update_target(self, target_level: CEFRLevel, target_exam: TargetExam) -> None:
        """Update learning target."""
        self.target_level = target_level
        self.target_exam = target_exam
        self._touch()

    def update_daily_goal(self, learning_goal: LearningGoal) -> None:
        """Update daily learning goal."""
        self.learning_goal = learning_goal
        self._touch()

    def add_weak_skill(self, skill: SkillArea) -> None:
        """Add a weak skill area if not already present."""
        if skill not in self.weak_skill_areas:
            self.weak_skill_areas.append(skill)
            self._touch()

    def add_strong_skill(self, skill: SkillArea) -> None:
        """Add a strong skill area if not already present."""
        if skill not in self.strong_skill_areas:
            self.strong_skill_areas.append(skill)
            self._touch()

    def remove_weak_skill(self, skill: SkillArea) -> None:
        """Remove a weak skill area."""
        if skill in self.weak_skill_areas:
            self.weak_skill_areas.remove(skill)
            self._touch()

    def _touch(self) -> None:
        """Update updated_at timestamp."""
        self.updated_at = datetime.now(timezone.utc)
