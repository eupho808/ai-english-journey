"""Tests for database infrastructure.

These tests require a running PostgreSQL instance.
They are skipped in environments without database access.
"""

import os

import pytest
from sqlalchemy import text
from sqlalchemy.exc import OperationalError

from aej.infrastructure.db import AsyncSessionLocal, engine


@pytest.mark.skipif(
    os.environ.get("SKIP_DB_TESTS") == "1",
    reason="Database tests disabled via SKIP_DB_TESTS",
)
@pytest.mark.asyncio
async def test_database_connection() -> None:
    """Verify database connection works."""
    try:
        async with AsyncSessionLocal() as session:
            result = await session.execute(text("SELECT 1"))
            assert result.scalar() == 1
    except OperationalError:
        pytest.skip("Database not available")


@pytest.mark.skipif(
    os.environ.get("SKIP_DB_TESTS") == "1",
    reason="Database tests disabled via SKIP_DB_TESTS",
)
@pytest.mark.asyncio
async def test_database_engine_dispose() -> None:
    """Verify database engine can be disposed."""
    await engine.dispose()
