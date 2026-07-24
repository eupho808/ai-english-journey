"""Tests for student model application services."""

import uuid

import pytest

from aej.modules.student_model.application.dtos import (
    CreateStudentModelCommand,
    UpdateStudentModelCommand,
)
from aej.modules.student_model.application.services import (
    CreateDefaultStudentModelUseCase,
    GetStudentModelUseCase,
    UpdateStudentModelUseCase,
)
from aej.modules.student_model.domain.exceptions import StudentModelNotFoundError
from aej.modules.student_model.tests.fakes import FakeStudentModelRepository


@pytest.fixture
def repository():
    """Provide fake student model repository."""
    return FakeStudentModelRepository()


@pytest.mark.asyncio
async def test_create_default_student_model(repository) -> None:
    """Default student model is created for user."""
    use_case = CreateDefaultStudentModelUseCase(repository)
    user_id = uuid.uuid4()

    result = await use_case.execute(CreateStudentModelCommand(user_id=user_id))

    assert result.user_id == user_id
    assert result.current_level == "A1"
    assert result.target_level == "B2"
    assert result.daily_minutes == 20


@pytest.mark.asyncio
async def test_create_idempotent(repository) -> None:
    """Creating student model twice returns existing model."""
    use_case = CreateDefaultStudentModelUseCase(repository)
    user_id = uuid.uuid4()

    first = await use_case.execute(CreateStudentModelCommand(user_id=user_id))
    second = await use_case.execute(CreateStudentModelCommand(user_id=user_id))

    assert first.id == second.id


@pytest.mark.asyncio
async def test_get_student_model(repository) -> None:
    """Student model can be retrieved."""
    create_use_case = CreateDefaultStudentModelUseCase(repository)
    user_id = uuid.uuid4()
    created = await create_use_case.execute(CreateStudentModelCommand(user_id=user_id))

    get_use_case = GetStudentModelUseCase(repository)
    result = await get_use_case.execute(user_id)

    assert result.id == created.id


@pytest.mark.asyncio
async def test_get_student_model_not_found(repository) -> None:
    """Missing student model raises error."""
    use_case = GetStudentModelUseCase(repository)

    with pytest.raises(StudentModelNotFoundError):
        await use_case.execute(uuid.uuid4())


@pytest.mark.asyncio
async def test_update_student_model(repository) -> None:
    """Student model can be updated."""
    create_use_case = CreateDefaultStudentModelUseCase(repository)
    user_id = uuid.uuid4()
    await create_use_case.execute(CreateStudentModelCommand(user_id=user_id))

    update_use_case = UpdateStudentModelUseCase(repository)
    result = await update_use_case.execute(
        UpdateStudentModelCommand(
            user_id=user_id,
            current_level="A2",
            daily_minutes=30,
        )
    )

    assert result.current_level == "A2"
    assert result.daily_minutes == 30
