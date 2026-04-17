import pytest
import pytest_asyncio
from bson import ObjectId
from datetime import datetime
from pymongo import AsyncMongoClient

from app.core.config import settings
from app.repositories.employee_repository import EmployeeRepository
from app.exceptions.custome_exception_classes import TaskDoesNotExists


@pytest_asyncio.fixture
async def db():
    client = AsyncMongoClient(settings.MONGODB_DEVELOPMENT_URL)
    database = client[settings.TESTING_DATABASE_NAME]

    await database["users"].delete_many({})
    await database["tasks"].delete_many({})
    await database["departments"].delete_many({})
    await database["user_department"].delete_many({})

    yield database

    await database["users"].delete_many({})
    await database["tasks"].delete_many({})
    await database["departments"].delete_many({})
    await database["user_department"].delete_many({})
    client.close()


@pytest.mark.asyncio
async def test_check_department_existance(db):
    repo = EmployeeRepository(db)

    dept = await db["departments"].insert_one({
        "department_name": "dev",
        "is_active": True
    })

    result = await repo.check_department_existance(str(dept.inserted_id))
    assert result is not None


@pytest.mark.asyncio
async def test_get_email_from_user_id(db):
    repo = EmployeeRepository(db)

    u1 = await db["users"].insert_one({"email": "a@test.com"})
    u2 = await db["users"].insert_one({"email": "b@test.com"})

    result = await repo.get_email_from_user_id([str(u1.inserted_id), str(u2.inserted_id)])
    assert result == ["a@test.com", "b@test.com"]


@pytest.mark.asyncio
async def test_get_all_department_of_user_repo(db):
    repo = EmployeeRepository(db)

    user_id = ObjectId()
    dept_id = ObjectId()

    await db["departments"].insert_one({
        "_id": dept_id,
        "department_name": "dev",
        "description": "desc",
        "created_at": datetime.now(),
        "is_active": True
    })

    await db["user_department"].insert_one({
        "user_id": user_id,
        "department_id": dept_id
    })

    result = await repo.get_all_department_of_user_repo({"user_id": str(user_id)})
    assert len(result["departments"]) == 1


@pytest.mark.asyncio
async def test_check_user_department_repo(db):
    repo = EmployeeRepository(db)

    dept = ObjectId()
    user = ObjectId()

    await db["user_department"].insert_one({
        "department_id": dept,
        "user_id": user,
        "is_active": True,
        "role": "admin"
    })

    result = await repo.check_user_department_repo(str(dept), str(user))
    assert result["role"] == "admin"


@pytest.mark.asyncio
async def test_create_new_task_repo(db):
    repo = EmployeeRepository(db)

    dept_id = ObjectId()
    user_id = ObjectId()

    await db["user_department"].insert_one({
        "department_id": dept_id,
        "user_id": user_id
    })

    class Task:
        title = "t"
        description = "d"
        assign_ids = [str(user_id)]
        custom_field = []
        due_date = None
        priority = "high"

    result = await repo.create_new_task_repo(Task, str(dept_id), {"user_id": str(user_id)})
    assert "task_id" in result


@pytest.mark.asyncio
async def test_get_all_assigned_task(db):
    repo = EmployeeRepository(db)

    user_id = ObjectId()
    dept_id = ObjectId()

    await db["tasks"].insert_one({
        "title": "t",
        "description": "d",
        "department_id": dept_id,
        "status": "pending",
        "custome_fields": [],
        "due_date": None,
        "priority": "high",
        "created_by": user_id,
        "created_at": datetime.now(),
        "Updated_at": datetime.now(),
        "updated_by": user_id,
        "assigned_ids": [user_id],
        "is_active": True
    })

    result = await repo.get_all_assigned_task({"user_id": str(user_id)})
    assert len(result["data"]) == 1


@pytest.mark.asyncio
async def test_get_task_by_id_success(db):
    repo = EmployeeRepository(db)

    dept_id = ObjectId()
    task = await db["tasks"].insert_one({
        "title": "t",
        "description": "d",
        "department_id": dept_id,
        "status": "pending",
        "custome_fields": [],
        "due_date": None,
        "priority": "high",
        "created_by": ObjectId(),
        "created_at": datetime.now(),
        "Updated_at": datetime.now(),
        "updated_by": ObjectId(),
        "is_active": True
    })

    result = await repo.get_task_by_id_repo(str(dept_id), str(task.inserted_id))
    assert result["title"] == "t"


@pytest.mark.asyncio
async def test_get_task_by_id_not_found(db):
    repo = EmployeeRepository(db)

    with pytest.raises(TaskDoesNotExists):
        await repo.get_task_by_id_repo(str(ObjectId()), str(ObjectId()))


@pytest.mark.asyncio
async def test_check_task_ownership(db):
    repo = EmployeeRepository(db)

    user_id = ObjectId()
    task = await db["tasks"].insert_one({
        "created_by": user_id,
        "is_active": True
    })

    result = await repo.check_task_ownership(str(user_id), str(task.inserted_id))
    assert result is not None


@pytest.mark.asyncio
async def test_update_task_by_id_repo(db):
    repo = EmployeeRepository(db)

    user_id = ObjectId()
    dept_id = ObjectId()

    task = await db["tasks"].insert_one({
        "title": "t",
        "description": "d",
        "department_id": dept_id,
        "status": "pending",
        "custome_fields": [],
        "due_date": None,
        "priority": "high",
        "created_by": user_id,
        "created_at": datetime.now(),
        "Updated_at": datetime.now(),
        "updated_by": user_id,
        "is_active": True
    })

    class Task:
        title = "t2"
        description = "d2"
        status = "done"
        custome_fields = []
        due_date = None
        priority = "low"

    result = await repo.update_task_by_id_repo(str(dept_id), str(task.inserted_id), Task, str(user_id))
    assert result["status"] == "done"


@pytest.mark.asyncio
async def test_assign_task_to_user_repo(db):
    repo = EmployeeRepository(db)

    task = await db["tasks"].insert_one({"assigned_ids": []})

    result = await repo.assign_task_to_user_repo(str(task.inserted_id), str(ObjectId()))
    assert result["message"] == "Task Updated Successfully"


@pytest.mark.asyncio
async def test_delete_task_repo(db):
    repo = EmployeeRepository(db)

    user_id = ObjectId()
    task = await db["tasks"].insert_one({"is_active": True})

    result = await repo.delete_task_repo(str(task.inserted_id), {"user_id": str(user_id)})
    assert result["message"] == "Task is Deleted Successfully"


@pytest.mark.asyncio
async def test_get_department_tasks_repo(db):
    repo = EmployeeRepository(db)

    dept_id = ObjectId()

    await db["tasks"].insert_one({
        "title": "t",
        "description": "d",
        "department_id": dept_id,
        "status": "pending",
        "custome_fields": [],
        "due_date": None,
        "priority": "high",
        "created_by": ObjectId(),
        "created_at": datetime.now(),
        "Updated_at": datetime.now(),
        "updated_by": ObjectId(),
        "is_active": True
    })

    result = await repo.get_department_tasks_repo(str(dept_id))
    assert len(result["data"]) == 1