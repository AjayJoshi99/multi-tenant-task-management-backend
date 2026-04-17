import pytest
from unittest.mock import AsyncMock, MagicMock

from app.services.employee_services import EmployeeServices
from app.exceptions.custome_exception_classes import NotAuthorized, DepartmentDoesNotExists


@pytest.fixture
def service():
    db = MagicMock()
    s = EmployeeServices(db)
    s.repo = MagicMock()
    s.caching = MagicMock()
    return s


@pytest.mark.asyncio
async def test_get_all_department_of_user(service):
    service.repo.get_all_department_of_user_repo = AsyncMock(return_value=["d1"])
    result = await service.get_all_department_of_user_service({"user_id": 1})
    assert result == ["d1"]


@pytest.mark.asyncio
async def test_create_new_task_success(service, monkeypatch):
    service.repo.check_department_existance = AsyncMock(return_value=True)
    service.repo.check_user_department_repo = AsyncMock(return_value=True)
    service.repo.create_new_task_repo = AsyncMock(return_value={"Assigned_ids": [1], "task_id": 10, "task": {"a": 1}})
    service.repo.get_email_from_user_id = AsyncMock(return_value=["a@mail.com"])

    mock_delay = MagicMock()
    monkeypatch.setattr("app.services.employee_services.send_notification_mail.delay", mock_delay)

    task_detail = MagicMock(title="t", description="d", priority="p", assign_ids=[1])
    curr_user = {"user_id": 1, "is_manager": False}

    result = await service.create_new_task_service(task_detail, 1, curr_user)

    assert result["task_id"] == 10


@pytest.mark.asyncio
async def test_create_new_task_invalid_department(service):
    service.repo.check_department_existance = AsyncMock(return_value=False)
    with pytest.raises(DepartmentDoesNotExists):
        await service.create_new_task_service(MagicMock(), 1, {"user_id": 1, "is_manager": False})


@pytest.mark.asyncio
async def test_create_new_task_not_authorized(service):
    service.repo.check_department_existance = AsyncMock(return_value=True)
    service.repo.check_user_department_repo = AsyncMock(return_value=False)
    with pytest.raises(NotAuthorized):
        await service.create_new_task_service(MagicMock(), 1, {"user_id": 1, "is_manager": False})


@pytest.mark.asyncio
async def test_get_assigned_tasks_cache_hit(service):
    service.caching.get_task_list_personal = MagicMock(return_value=["cached"])
    result = await service.get_assigned_tasks_service({"user_id": 1})
    assert result == ["cached"]


@pytest.mark.asyncio
async def test_get_assigned_tasks_cache_miss(service):
    service.caching.get_task_list_personal = MagicMock(return_value=None)
    service.repo.get_all_assigned_task = AsyncMock(return_value={"task_ids": [1], "data": ["t"]})
    result = await service.get_assigned_tasks_service({"user_id": 1})
    assert result == ["t"]


@pytest.mark.asyncio
async def test_get_task_by_id_success(service):
    service.repo.check_department_existance = AsyncMock(return_value=True)
    service.repo.check_user_department_repo = AsyncMock(return_value=True)
    service.caching.get_task = MagicMock(return_value=None)
    service.repo.get_task_by_id_repo = AsyncMock(return_value={"id": 1})

    result = await service.get_task_by_id_service(1, 1, {"user_id": 1, "is_manager": False})
    assert result == {"id": 1}


@pytest.mark.asyncio
async def test_get_task_by_id_not_authorized(service):
    service.repo.check_department_existance = AsyncMock(return_value=True)
    service.repo.check_user_department_repo = AsyncMock(return_value=False)
    with pytest.raises(NotAuthorized):
        await service.get_task_by_id_service(1, 1, {"user_id": 1, "is_manager": False})


@pytest.mark.asyncio
async def test_update_task_success(service):
    service.repo.check_department_existance = AsyncMock(return_value=True)
    service.repo.check_user_department_repo = AsyncMock(return_value={"role": "admin"})
    service.repo.check_task_ownership = AsyncMock(return_value=True)
    service.repo.update_task_by_id_repo = AsyncMock(return_value={"id": 1})

    task = MagicMock(task_id=1)
    result = await service.update_task_by_id(1, task, {"user_id": 1, "is_manager": False})
    assert result == {"id": 1}


@pytest.mark.asyncio
async def test_update_task_not_authorized(service):
    service.repo.check_department_existance = AsyncMock(return_value=True)
    service.repo.check_user_department_repo = AsyncMock(return_value={"role": "user"})
    service.repo.check_task_ownership = AsyncMock(return_value=False)

    task = MagicMock(task_id=1)

    with pytest.raises(NotAuthorized):
        await service.update_task_by_id(1, task, {"user_id": 1, "is_manager": False})


@pytest.mark.asyncio
async def test_assign_task_success(service, monkeypatch):
    service.repo.check_department_existance = AsyncMock(return_value=True)
    service.repo.check_task_ownership = AsyncMock(return_value=True)
    service.repo.check_user_department_repo = AsyncMock(side_effect=[{"role": "admin"}, True])
    service.repo.get_task_by_id_repo = AsyncMock(return_value={"title": "t", "description": "d", "priority": "p"})
    service.repo.get_email_from_user_id = AsyncMock(return_value=["a@mail.com"])
    service.repo.assign_task_to_user_repo = AsyncMock(return_value="done")

    mock_delay = MagicMock()
    monkeypatch.setattr("app.services.employee_services.send_notification_mail.delay", mock_delay)

    result = await service.assign_task_service(1, 1, 2, {"user_id": 1, "is_manager": False})
    assert result == "done"


@pytest.mark.asyncio
async def test_delete_task_not_authorized(service):
    service.repo.check_user_department_repo = AsyncMock(return_value={"role": "user"})

    with pytest.raises(NotAuthorized):
        await service.delete_task_service(1, 1, {"user_id": 1, "is_manager": False})


@pytest.mark.asyncio
async def test_delete_task_success(service):
    service.repo.check_user_department_repo = AsyncMock(return_value={"role": "admin"})
    service.repo.delete_task_repo = AsyncMock(return_value="deleted")
    result = await service.delete_task_service(1, 1, {"user_id": 1, "is_manager": False})
    assert result == "deleted"


@pytest.mark.asyncio
async def test_get_department_tasks_cache_hit(service):
    service.repo.check_user_department_repo = AsyncMock(return_value={"role": "admin"})
    service.caching.get_task_list_personal = MagicMock(return_value=["cached"])
    result = await service.get_department_tasks_service(1, {"user_id": 1, "is_manager": False})
    assert result == ["cached"]


@pytest.mark.asyncio
async def test_get_department_tasks_cache_miss(service):
    service.repo.check_user_department_repo = AsyncMock(return_value={"role": "admin"})
    service.caching.get_task_list_personal = MagicMock(return_value=None)
    service.repo.get_department_tasks_repo = AsyncMock(return_value={"task_ids": [1], "data": ["t"]})
    result = await service.get_department_tasks_service(1, {"user_id": 1, "is_manager": False})
    assert result == ["t"]