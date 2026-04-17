import pytest
from unittest.mock import AsyncMock, MagicMock

from app.services.deptartment_admin_services import DepartmentAdminServices
from app.exceptions.custome_exception_classes import DepartmentDoesNotExists


@pytest.fixture
def service():
    db = MagicMock()
    s = DepartmentAdminServices(db)
    s.repo = MagicMock()
    return s


@pytest.fixture
def curr_user():
    return {"user_id": 1, "is_manager": True}


@pytest.mark.asyncio
async def test_add_user_success(service, curr_user):
    service.repo.check_department_existance = AsyncMock(return_value=True)
    service.repo.add_user_to_department_repo = AsyncMock(return_value="added")

    result = await service.add_user_to_department_service(1, [2, 3], curr_user)
    assert result == "added"


@pytest.mark.asyncio
async def test_add_user_invalid_department(service, curr_user):
    service.repo.check_department_existance = AsyncMock(return_value=False)

    with pytest.raises(DepartmentDoesNotExists):
        await service.add_user_to_department_service(1, [2], curr_user)


@pytest.mark.asyncio
async def test_get_all_users_success(service, curr_user):
    service.repo.check_department_existance = AsyncMock(return_value=True)
    service.repo.get_all_department_users_repo = AsyncMock(return_value=["u1"])

    result = await service.get_all_department_users(1, [], curr_user)
    assert result == ["u1"]


@pytest.mark.asyncio
async def test_get_all_users_invalid_department(service, curr_user):
    service.repo.check_department_existance = AsyncMock(return_value=False)

    with pytest.raises(DepartmentDoesNotExists):
        await service.get_all_department_users(1, [], curr_user)


@pytest.mark.asyncio
async def test_delete_user_success(service, curr_user):
    service.repo.check_department_existance = AsyncMock(return_value=True)
    service.repo.delete_user_repo = AsyncMock(return_value="deleted")

    result = await service.delete_user_service(1, 2, curr_user)
    assert result == "deleted"


@pytest.mark.asyncio
async def test_delete_user_invalid_department(service, curr_user):
    service.repo.check_department_existance = AsyncMock(return_value=False)

    with pytest.raises(DepartmentDoesNotExists):
        await service.delete_user_service(1, 2, curr_user)


@pytest.mark.asyncio
async def test_change_admin_role_success(service, curr_user):
    service.repo.check_department_user_existance = AsyncMock(return_value=True)
    service.repo.change_admin_role_repo = AsyncMock(return_value="updated")

    result = await service.change_admin_role(1, 2, curr_user)
    assert result == "updated"


@pytest.mark.asyncio
async def test_change_admin_role_invalid(service, curr_user):
    service.repo.check_department_user_existance = AsyncMock(return_value=False)

    with pytest.raises(DepartmentDoesNotExists):
        await service.change_admin_role(1, 2, curr_user)