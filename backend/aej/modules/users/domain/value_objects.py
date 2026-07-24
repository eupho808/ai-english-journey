"""Value objects for users module."""

import re
from dataclasses import dataclass
from enum import Enum

from aej.modules.users.domain.exceptions import InvalidEmailError, InvalidPasswordError

EMAIL_PATTERN = re.compile(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$")
MIN_PASSWORD_LENGTH = 8


@dataclass(frozen=True)
class Email:
    """Email value object."""

    value: str

    def __post_init__(self) -> None:
        """Validate email format."""
        normalized = self.value.strip().lower()
        if not EMAIL_PATTERN.match(normalized):
            raise InvalidEmailError(f"Invalid email format: {self.value}")
        if ".." in normalized or normalized.startswith(".") or normalized.endswith("."):
            raise InvalidEmailError(f"Invalid email format: {self.value}")

    def __str__(self) -> str:
        """Return normalized email string."""
        return self.value.strip().lower()


@dataclass(frozen=True)
class HashedPassword:
    """Hashed password value object."""

    value: str

    def __post_init__(self) -> None:
        """Ensure value is non-empty."""
        if not self.value or not self.value.strip():
            raise InvalidPasswordError("Password hash cannot be empty")


class UserRole(Enum):
    """User role enum."""

    STUDENT = "student"
    ADMIN = "admin"
    TEACHER = "teacher"
    CONTENT_EDITOR = "content_editor"


def validate_plain_password(password: str) -> None:
    """Validate plain password meets minimum requirements."""
    if len(password) < MIN_PASSWORD_LENGTH:
        raise InvalidPasswordError(
            f"Password must be at least {MIN_PASSWORD_LENGTH} characters long"
        )
