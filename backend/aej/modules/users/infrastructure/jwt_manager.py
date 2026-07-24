"""JWT token manager implementation."""

import uuid
from datetime import datetime, timedelta, timezone

from jose import JWTError, jwt

from aej.config import Settings
from aej.modules.users.application.interfaces import TokenManager, TokenType


class JWTTokenManager(TokenManager):
    """JWT token manager."""

    def __init__(self, settings: Settings) -> None:
        """Initialize with application settings."""
        self._secret = settings.secret_key
        self._algorithm = "HS256"
        self._default_access_ttl = settings.access_token_expire_minutes
        self._default_refresh_ttl = settings.refresh_token_expire_days * 24 * 60

    def create_token(
        self,
        user_id: uuid.UUID,
        token_type: str,
        expires_delta_minutes: int | None = None,
    ) -> str:
        """Create a JWT token."""
        if token_type == TokenType.ACCESS:
            ttl = expires_delta_minutes or self._default_access_ttl
        elif token_type == TokenType.REFRESH:
            ttl = expires_delta_minutes or self._default_refresh_ttl
        else:
            raise ValueError(f"Unknown token type: {token_type}")

        now = datetime.now(timezone.utc)
        expires_at = now + timedelta(minutes=ttl)

        payload = {
            "sub": str(user_id),
            "type": token_type,
            "iat": now,
            "exp": expires_at,
        }

        return jwt.encode(payload, self._secret, algorithm=self._algorithm)

    def verify_token(self, token: str, token_type: str) -> uuid.UUID:
        """Verify a JWT token and return user_id."""
        try:
            payload = jwt.decode(token, self._secret, algorithms=[self._algorithm])
        except JWTError as exc:
            raise ValueError("Invalid token") from exc

        if payload.get("type") != token_type:
            raise ValueError("Invalid token type")

        user_id_str = payload.get("sub")
        if not user_id_str:
            raise ValueError("Invalid token payload")

        return uuid.UUID(user_id_str)
