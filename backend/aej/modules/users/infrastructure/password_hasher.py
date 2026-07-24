"""Argon2 password hasher implementation."""

from passlib.context import CryptContext

from aej.modules.users.application.interfaces import PasswordHasher


class Argon2PasswordHasher(PasswordHasher):
    """Argon2id password hasher."""

    def __init__(self) -> None:
        """Initialize crypt context with Argon2id."""
        self._context = CryptContext(
            schemes=["argon2"],
            deprecated="auto",
            argon2__type="ID",
            argon2__memory_cost=65536,
            argon2__time_cost=3,
            argon2__parallelism=4,
            argon2__hash_len=32,
            argon2__salt_len=16,
        )

    def hash(self, plain_password: str) -> str:
        """Hash a plain password."""
        return self._context.hash(plain_password)

    def verify(self, plain_password: str, hashed_password: str) -> bool:
        """Verify plain password against hash."""
        return self._context.verify(plain_password, hashed_password)
