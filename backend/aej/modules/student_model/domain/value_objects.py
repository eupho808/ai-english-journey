"""Value objects for student_model module."""

from dataclasses import dataclass
from enum import Enum

from aej.modules.student_model.domain.exceptions import InvalidCEFRLevelError


class CEFRLevel(Enum):
    """CEFR proficiency levels."""

    A1 = "A1"
    A2 = "A2"
    B1 = "B1"
    B2 = "B2"
    C1 = "C1"
    C2 = "C2"

    @classmethod
    def from_string(cls, value: str) -> "CEFRLevel":
        """Create CEFRLevel from string."""
        try:
            return cls(value.upper())
        except ValueError as exc:
            raise InvalidCEFRLevelError(f"Invalid CEFR level: {value}") from exc


class TargetExam(Enum):
    """Target English exams."""

    NONE = "none"
    IELTS = "ielts"
    TOEFL = "toefl"
    FCE = "fce"
    CAE = "cae"

    @classmethod
    def from_string(cls, value: str) -> "TargetExam":
        """Create TargetExam from string."""
        try:
            return cls(value.lower())
        except ValueError as exc:
            return cls.NONE


class SkillArea(Enum):
    """English skill areas."""

    GRAMMAR = "grammar"
    VOCABULARY = "vocabulary"
    LISTENING = "listening"
    READING = "reading"
    WRITING = "writing"
    SPEAKING = "speaking"


@dataclass(frozen=True)
class LearningGoal:
    """Learning goal value object."""

    daily_minutes: int

    MIN_DAILY_MINUTES = 5
    MAX_DAILY_MINUTES = 120

    def __post_init__(self) -> None:
        """Validate daily minutes."""
        if self.daily_minutes < self.MIN_DAILY_MINUTES:
            from aej.modules.student_model.domain.exceptions import DailyGoalTooLowError

            raise DailyGoalTooLowError(
                f"Daily goal must be at least {self.MIN_DAILY_MINUTES} minutes"
            )
        if self.daily_minutes > self.MAX_DAILY_MINUTES:
            from aej.modules.student_model.domain.exceptions import DailyGoalTooHighError

            raise DailyGoalTooHighError(
                f"Daily goal must be at most {self.MAX_DAILY_MINUTES} minutes"
            )
