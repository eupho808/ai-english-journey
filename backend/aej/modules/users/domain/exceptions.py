"""Domain exceptions for users module."""


class UserDomainError(Exception):
    """Base exception for user domain errors."""

    pass


class InvalidEmailError(UserDomainError):
    """Raised when email format is invalid."""

    pass


class InvalidPasswordError(UserDomainError):
    """Raised when password does not meet requirements."""

    pass


class UserAlreadyExistsError(UserDomainError):
    """Raised when trying to create a user with an existing email."""

    pass


class InvalidCredentialsError(UserDomainError):
    """Raised when login credentials are invalid."""

    pass


class InactiveUserError(UserDomainError):
    """Raised when user is inactive."""

    pass
