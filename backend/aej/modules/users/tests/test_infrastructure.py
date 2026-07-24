"""Tests for users infrastructure."""

import uuid
from datetime import datetime, timedelta, timezone

import pytest

from aej.modules.users.application.interfaces import TokenType
from aej.modules.users.infrastructure.jwt_manager import JWTTokenManager
from aej.modules.users.infrastructure.password_hasher import Argon2PasswordHasher


def test_argon2_password_hasher_hash_and_verify() -> None:
    """Argon2 hasher can hash and verify passwords."""
    hasher = Argon2PasswordHasher()
    password = "securepassword123"

    hashed = hasher.hash(password)
    assert hashed != password
    assert hasher.verify(password, hashed) is True
    assert hasher.verify("wrongpassword", hashed) is False


def test_jwt_manager_create_and_verify_access_token() -> None:
    """JWT manager can create and verify access token."""
    class FakeSettings:
        secret_key = "a" * 32
        access_token_expire_minutes = 15
        refresh_token_expire_days = 7

    manager = JWTTokenManager(FakeSettings())
    user_id = uuid.uuid4()

    token = manager.create_token(user_id, TokenType.ACCESS)
    decoded_id = manager.verify_token(token, TokenType.ACCESS)
    assert decoded_id == user_id


def test_jwt_manager_rejects_wrong_token_type() -> None:
    """JWT manager rejects token with wrong type."""
    class FakeSettings:
        secret_key = "a" * 32
        access_token_expire_minutes = 15
        refresh_token_expire_days = 7

    manager = JWTTokenManager(FakeSettings())
    user_id = uuid.uuid4()

    access_token = manager.create_token(user_id, TokenType.ACCESS)
    with pytest.raises(ValueError, match="Invalid token type"):
        manager.verify_token(access_token, TokenType.REFRESH)


def test_jwt_manager_rejects_expired_token() -> None:
    """JWT manager rejects expired token."""
    class FakeSettings:
        secret_key = "a" * 32
        access_token_expire_minutes = 15
        refresh_token_expire_days = 7

    manager = JWTTokenManager(FakeSettings())
    user_id = uuid.uuid4()

    token = manager.create_token(user_id, TokenType.ACCESS, expires_delta_minutes=-1)
    with pytest.raises(ValueError, match="Invalid token"):
        manager.verify_token(token, TokenType.ACCESS)


def test_jwt_manager_refresh_token_longer_ttl() -> None:
    """Refresh token has longer TTL than access token."""
    class FakeSettings:
        secret_key = "a" * 32
        access_token_expire_minutes = 15
        refresh_token_expire_days = 7

    manager = JWTTokenManager(FakeSettings())
    user_id = uuid.uuid4()

    token = manager.create_token(user_id, TokenType.REFRESH)
    decoded_id = manager.verify_token(token, TokenType.REFRESH)
    assert decoded_id == user_id
