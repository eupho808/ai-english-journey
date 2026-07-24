"""Tests for users domain model."""

import pytest

from aej.modules.users.domain.entities import User
from aej.modules.users.domain.exceptions import (
    InactiveUserError,
    InvalidEmailError,
    InvalidPasswordError,
)
from aej.modules.users.domain.value_objects import (
    Email,
    HashedPassword,
    UserRole,
    validate_plain_password,
)


def test_email_valid() -> None:
    """Valid email is normalized."""
    email = Email(" Test@Example.COM ")
    assert str(email) == "test@example.com"


def test_email_invalid_format() -> None:
    """Invalid email raises error."""
    with pytest.raises(InvalidEmailError):
        Email("not-an-email")


def test_hashed_password_non_empty() -> None:
    """Empty password hash raises error."""
    with pytest.raises(InvalidPasswordError):
        HashedPassword("")


def test_user_default_role_is_student() -> None:
    """New user has student role by default."""
    user = User(
        email=Email("student@example.com"),
        hashed_password=HashedPassword("hashed"),
    )
    assert user.role == UserRole.STUDENT
    assert user.is_active is True


def test_user_deactivate_and_activate() -> None:
    """User can be deactivated and activated."""
    user = User(
        email=Email("user@example.com"),
        hashed_password=HashedPassword("hashed"),
    )
    user.deactivate()
    assert user.is_active is False

    with pytest.raises(InactiveUserError):
        user.ensure_active()

    user.activate()
    assert user.is_active is True
    user.ensure_active()


def test_user_change_password() -> None:
    """User can change password."""
    user = User(
        email=Email("user@example.com"),
        hashed_password=HashedPassword("old_hash"),
    )
    user.change_password(HashedPassword("new_hash"))
    assert user.hashed_password.value == "new_hash"


def test_validate_plain_password_too_short() -> None:
    """Short password is rejected."""
    with pytest.raises(InvalidPasswordError):
        validate_plain_password("short")


def test_validate_plain_password_valid() -> None:
    """Valid password passes."""
    validate_plain_password("securepassword123")
