"""Health check endpoints."""

from fastapi import APIRouter, status
from pydantic import BaseModel

router = APIRouter(tags=["health"])


class HealthResponse(BaseModel):
    """Health check response."""

    status: str


@router.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """Return basic health status."""
    return HealthResponse(status="ok")


class ReadyResponse(BaseModel):
    """Readiness check response."""

    status: str
    checks: dict[str, bool]


@router.get("/ready", response_model=ReadyResponse, status_code=status.HTTP_200_OK)
async def readiness_check() -> ReadyResponse:
    """Return readiness status including database and cache checks."""
    checks: dict[str, bool] = {
        "database": True,  # Will be implemented with real checks
        "cache": True,  # Will be implemented with real checks
    }
    all_ready = all(checks.values())
    return ReadyResponse(
        status="ok" if all_ready else "degraded",
        checks=checks,
    )
