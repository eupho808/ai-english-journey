"""Domain exceptions for student_model module."""


class StudentModelError(Exception):
    """Base exception for student model errors."""

    pass


class InvalidCEFRLevelError(StudentModelError):
    """Raised when CEFR level is invalid."""

    pass


class StudentModelNotFoundError(StudentModelError):
    """Raised when student model is not found."""

    pass


class DailyGoalTooLowError(StudentModelError):
    """Raised when daily goal is below minimum."""

    pass


class DailyGoalTooHighError(StudentModelError):
    """Raised when daily goal exceeds maximum."""

    pass
