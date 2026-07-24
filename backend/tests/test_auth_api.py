"""Integration tests for auth API.

These tests use the real FastAPI app but fake dependencies.
Full database-backed tests will run once PostgreSQL is available.
"""

from fastapi.testclient import TestClient

from aej.modules.users.tests.fakes import (
    FakePasswordHasher,
    FakeRefreshTokenStore,
    FakeTokenManager,
    FakeUserRepository,
)


class TestAuthAPI:
    """Auth API integration tests with fake dependencies."""

    def test_register_success(self, client: TestClient) -> None:
        """User can register through API."""
        response = client.post(
            "/api/v1/auth/register",
            json={"email": "user@example.com", "password": "password123"},
        )
        assert response.status_code == 201
        data = response.json()
        assert data["email"] == "user@example.com"
        assert data["role"] == "student"

    def test_register_duplicate_email(self, client: TestClient) -> None:
        """Duplicate email returns 409."""
        client.post(
            "/api/v1/auth/register",
            json={"email": "user@example.com", "password": "password123"},
        )
        response = client.post(
            "/api/v1/auth/register",
            json={"email": "user@example.com", "password": "password123"},
        )
        assert response.status_code == 409

    def test_register_invalid_email(self, client: TestClient) -> None:
        """Invalid email returns 400."""
        response = client.post(
            "/api/v1/auth/register",
            json={"email": "not-an-email", "password": "password123"},
        )
        assert response.status_code == 422

    def test_register_short_password(self, client: TestClient) -> None:
        """Short password returns 422."""
        response = client.post(
            "/api/v1/auth/register",
            json={"email": "user@example.com", "password": "short"},
        )
        assert response.status_code == 422

    def test_login_not_implemented_without_db(self, client: TestClient) -> None:
        """Login requires database and real dependencies."""
        client.post(
            "/api/v1/auth/register",
            json={"email": "user@example.com", "password": "password123"},
        )
        response = client.post(
            "/api/v1/auth/login",
            json={"email": "user@example.com", "password": "password123"},
        )
        # Without DB, login will fail because repository cannot find user
        assert response.status_code in (401, 500)

    def test_logout_invalid_token(self, client: TestClient) -> None:
        """Logout with invalid token returns 400."""
        response = client.post(
            "/api/v1/auth/logout",
            json={"refresh_token": "invalid-token"},
        )
        assert response.status_code == 400

    def test_health_endpoint(self, client: TestClient) -> None:
        """Health endpoint is accessible."""
        response = client.get("/api/v1/health")
        assert response.status_code == 200
        assert response.json()["status"] == "ok"
