"""Domain entities for users module."""

import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone

from aej.modules.users.domain.exceptions import InactiveUserError
from aej.modules.users.domain.value_objects import Email, HashedPassword, UserRole


@dataclass
class User:
    """User domain entity."""

    email: Email
    hashed_password: HashedPassword
    id: uuid.UUID = field(default_factory=uuid.uuid4)
    is_active: bool = True
    is_verified: bool = False
    role: UserRole = UserRole.STUDENT
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def verify(self) -> None:
        """Mark user as verified."""
        self.is_verified = True
        self.updated_at = datetime.now(timezone.utc)

    def deactivate(self) -> None:
        """Deactivate user account."""
        self.is_active = False
        self.updated_at = datetime.now(timezone.utc)

    def activate(self) -> None:
        """Activate user account."""
        self.is_active = True
        self.updated_at = datetime.now(timezone.utc)

    def change_password(self, new_hashed_password: HashedPassword) -> None:
        """Change user's password."""
        self.hashed_password = new_hashed_password
        self.updated_at = datetime.now(timezone.utc)

    def ensure_active(self) -> None:
        """Raise if user is not active."""
        if not self.is_active:
            raise InactiveUserError("User account is inactive")

    def is_admin(self) -> bool:
        """Return True if user has admin role."""
        return self.role == UserRole.ADMIN
