import pytest
from unittest.mock import AsyncMock, MagicMock

from app.services.manager_services import ManagerServices
from app.exceptions.custome_exception_classes import (
    DepartmentAlreadyExists,
    DepartmentDoesNotExists,
    UserDoesNotExists,
    UserAlreadyExists
)

@pytest.fixture
def manager_service():
    db_mock = MagicMock()
    service = ManagerServices(db_mock)
    service.repo = MagicMock() 
    return service


@pytest.mark.asyncio
async def test_create_department_success(manager_service):
    manager_service.repo.check_department_exixtance = AsyncMock(return_value=False)
    manager_service.repo.add_department_repo = AsyncMock(return_value="created")

    department = MagicMock()
    user_data = {"user_id": 1}

    result = await manager_service.create_department_service(department, user_data)

    assert result == "created"


@pytest.mark.asyncio
async def test_create_department_already_exists(manager_service):
    manager_service.repo.check_department_exixtance = AsyncMock(return_value=True)

    department = MagicMock()
    user_data = {"user_id": 1}

    with pytest.raises(DepartmentAlreadyExists):
        await manager_service.create_department_service(department, user_data)


@pytest.mark.asyncio
async def test_get_all_users(manager_service):
    manager_service.repo.get_all_users = AsyncMock(return_value=["user1", "user2"])

    result = await manager_service.get_all_users_service(user_data={})

    assert result == ["user1", "user2"]


@pytest.mark.asyncio
async def test_get_all_departments(manager_service):
    manager_service.repo.get_all_departments_repo = AsyncMock(return_value=["dept1"])

    result = await manager_service.get_all_departments(user_data={})

    assert result == ["dept1"]


@pytest.mark.asyncio
async def test_add_admin_success(manager_service):
    manager_service.repo.check_user_department_existance = AsyncMock(
        return_value={
            "department": True,
            "user": True,
            "user_department": False
        }
    )

    manager_service.repo.add_admin_to_department_repo = AsyncMock(return_value="added")

    result = await manager_service.add_admin_to_department_service(
        department_id=1,
        user_id=2,
        curr_user={"user_id": 99}
    )

    assert result == "added"


@pytest.mark.asyncio
async def test_add_admin_invalid_department(manager_service):
    manager_service.repo.check_user_department_existance = AsyncMock(
        return_value={"department": False, "user": True, "user_department": False}
    )

    with pytest.raises(DepartmentDoesNotExists):
        await manager_service.add_admin_to_department_service(1, 2, {})


@pytest.mark.asyncio
async def test_add_admin_user_not_exists(manager_service):
    manager_service.repo.check_user_department_existance = AsyncMock(
        return_value={"department": True, "user": False, "user_department": False}
    )

    with pytest.raises(UserDoesNotExists):
        await manager_service.add_admin_to_department_service(1, 2, {})


@pytest.mark.asyncio
async def test_add_admin_user_not_exists(manager_service):
    manager_service.repo.check_user_department_existance = AsyncMock(
        return_value={"department": True, "user": False, "user_department": False}
    )

    with pytest.raises(UserDoesNotExists):
        await manager_service.add_admin_to_department_service(1, 2, {})


@pytest.mark.asyncio
async def test_add_admin_already_exists(manager_service):
    manager_service.repo.check_user_department_existance = AsyncMock(
        return_value={"department": True, "user": True, "user_department": True}
    )

    with pytest.raises(UserAlreadyExists):
        await manager_service.add_admin_to_department_service(1, 2, {})


@pytest.mark.asyncio
async def test_delete_department_success(manager_service):
    manager_service.repo.check_user_department_existance = AsyncMock(
        return_value={"department": True}
    )

    manager_service.repo.delete_department_repo = AsyncMock(return_value="deleted")

    result = await manager_service.delete_department_service(
        department_id=1,
        curr_user={"user_id": 1}
    )

    assert result == "deleted"


@pytest.mark.asyncio
async def test_delete_department_invalid(manager_service):
    manager_service.repo.check_user_department_existance = AsyncMock(
        return_value={"department": False}
    )

    with pytest.raises(DepartmentDoesNotExists):
        await manager_service.delete_department_service(1, {"user_id": 1})