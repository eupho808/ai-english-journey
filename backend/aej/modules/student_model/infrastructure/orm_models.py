"""SQLAlchemy ORM models for student_model module."""

import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from aej.infrastructure.db import Base


class StudentModelORM(Base):
    """Student model ORM model."""

    __tablename__ = "student_models"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )
    current_level: Mapped[str] = mapped_column(String(10), nullable=False)
    target_level: Mapped[str] = mapped_column(String(10), nullable=False)
    target_exam: Mapped[str | None] = mapped_column(String(50), nullable=True)
    native_language: Mapped[str] = mapped_column(
        String(10),
        default="ru",
        nullable=False,
    )
    daily_goal_minutes: Mapped[int] = mapped_column(
        Integer,
        default=20,
        nullable=False,
    )
    learning_style: Mapped[dict | None] = mapped_column(
        JSONB,
        default=dict,
        nullable=False,
    )
    weak_skill_areas: Mapped[list | None] = mapped_column(
        JSONB,
        default=list,
        nullable=False,
    )
    strong_skill_areas: Mapped[list | None] = mapped_column(
        JSONB,
        default=list,
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
