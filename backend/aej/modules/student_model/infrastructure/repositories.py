"""Student model repository implementation."""

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from aej.modules.student_model.domain.entities import StudentModel
from aej.modules.student_model.domain.value_objects import (
    CEFRLevel,
    LearningGoal,
    SkillArea,
    TargetExam,
)
from aej.modules.student_model.infrastructure.orm_models import StudentModelORM


class SQLAlchemyStudentModelRepository:
    """SQLAlchemy implementation of student model repository."""

    def __init__(self, session: AsyncSession) -> None:
        """Initialize with database session."""
        self._session = session

    def _to_domain(self, orm: StudentModelORM) -> StudentModel:
        """Convert ORM to domain entity."""
        return StudentModel(
            id=orm.id,
            user_id=orm.user_id,
            current_level=CEFRLevel.from_string(orm.current_level),
            target_level=CEFRLevel.from_string(orm.target_level),
            learning_goal=LearningGoal(orm.daily_goal_minutes),
            target_exam=TargetExam.from_string(orm.target_exam or "none"),
            native_language=orm.native_language,
            weak_skill_areas=[SkillArea(skill) for skill in orm.weak_skill_areas or []],
            strong_skill_areas=[SkillArea(skill) for skill in orm.strong_skill_areas or []],
            created_at=orm.created_at,
            updated_at=orm.updated_at,
        )

    def _to_orm(self, student_model: StudentModel) -> StudentModelORM:
        """Convert domain entity to ORM."""
        return StudentModelORM(
            id=student_model.id,
            user_id=student_model.user_id,
            current_level=student_model.current_level.value,
            target_level=student_model.target_level.value,
            target_exam=student_model.target_exam.value,
            native_language=student_model.native_language,
            daily_goal_minutes=student_model.learning_goal.daily_minutes,
            weak_skill_areas=[skill.value for skill in student_model.weak_skill_areas],
            strong_skill_areas=[skill.value for skill in student_model.strong_skill_areas],
            created_at=student_model.created_at,
            updated_at=student_model.updated_at,
        )

    async def get_by_user_id(self, user_id: uuid.UUID) -> StudentModel | None:
        """Get student model by user ID."""
        result = await self._session.execute(
            select(StudentModelORM).where(StudentModelORM.user_id == user_id)
        )
        orm = result.scalar_one_or_none()
        if orm is None:
            return None
        return self._to_domain(orm)

    async def get_by_id(self, student_model_id: uuid.UUID) -> StudentModel | None:
        """Get student model by ID."""
        orm = await self._session.get(StudentModelORM, student_model_id)
        if orm is None:
            return None
        return self._to_domain(orm)

    async def save(self, student_model: StudentModel) -> StudentModel:
        """Save student model. Creates or updates."""
        existing = await self._session.get(StudentModelORM, student_model.id)
        if existing:
            existing.current_level = student_model.current_level.value
            existing.target_level = student_model.target_level.value
            existing.target_exam = student_model.target_exam.value
            existing.native_language = student_model.native_language
            existing.daily_goal_minutes = student_model.learning_goal.daily_minutes
            existing.weak_skill_areas = [
                skill.value for skill in student_model.weak_skill_areas
            ]
            existing.strong_skill_areas = [
                skill.value for skill in student_model.strong_skill_areas
            ]
            existing.updated_at = student_model.updated_at
        else:
            orm = self._to_orm(student_model)
            self._session.add(orm)

        await self._session.flush()
        return student_model

    async def exists_for_user(self, user_id: uuid.UUID) -> bool:
        """Check if student model exists for user."""
        result = await self._session.execute(
            select(StudentModelORM.id).where(StudentModelORM.user_id == user_id)
        )
        return result.scalar_one_or_none() is not None
