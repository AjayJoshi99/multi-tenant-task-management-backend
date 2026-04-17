import pytest
import pytest_asyncio
from bson import ObjectId
from datetime import datetime
from pymongo import AsyncMongoClient

from app.core.config import settings
from app.repositories.department_admin_repository import DepartmentAdminRepository
from app.exceptions.custome_exception_classes import UserDoesNotExists


@pytest_asyncio.fixture
async def db():
    client = AsyncMongoClient(settings.MONGODB_DEVELOPMENT_URL)
    database = client[settings.TESTING_DATABASE_NAME]

    await database["users"].delete_many({})
    await database["departments"].delete_many({})
    await database["user_department"].delete_many({})

    yield database

    await database["users"].delete_many({})
    await database["departments"].delete_many({})
    await database["user_department"].delete_many({})
    client.close()


@pytest.mark.asyncio
async def test_check_department_existance_true(db):
    repo = DepartmentAdminRepository(db)

    dept = await db["departments"].insert_one({
        "department_name": "dev",
        "is_active": True
    })

    result = await repo.check_department_existance(str(dept.inserted_id))
    assert result is True


@pytest.mark.asyncio
async def test_check_department_existance_false(db):
    repo = DepartmentAdminRepository(db)

    result = await repo.check_department_existance(str(ObjectId()))
    assert result is False


@pytest.mark.asyncio
async def test_check_department_user_existance(db):
    repo = DepartmentAdminRepository(db)

    dept = ObjectId()
    user = ObjectId()

    await db["user_department"].insert_one({
        "department_id": dept,
        "user_id": user
    })

    result = await repo.check_department_user_existance(str(dept), str(user))
    assert result is not None


@pytest.mark.asyncio
async def test_add_user_to_department_repo(db):
    repo = DepartmentAdminRepository(db)

    dept_id = ObjectId()
    user_id = ObjectId()

    await db["users"].insert_one({"_id": user_id})

    class Users:
        user_ids = [str(user_id), str(ObjectId())]

    result = await repo.add_user_to_department_repo(str(dept_id), Users, {"user_id": str(ObjectId())})

    assert len(result["added_users"]) == 1
    assert len(result["wrong_id_users"]) == 1


@pytest.mark.asyncio
async def test_get_all_department_users_repo(db):
    repo = DepartmentAdminRepository(db)

    dept_id = ObjectId()
    user_id = ObjectId()

    await db["users"].insert_one({
        "_id": user_id,
        "name": "ajay",
        "email": "ajay@test.com",
        "is_active": True
    })

    await db["user_department"].insert_one({
        "department_id": dept_id,
        "user_id": user_id,
        "role": "user"
    })

    result = await repo.get_all_department_users_repo(str(dept_id))
    assert len(result["users"]) == 1


@pytest.mark.asyncio
async def test_delete_user_repo(db):
    repo = DepartmentAdminRepository(db)

    dept_id = ObjectId()
    user_id = ObjectId()

    await db["user_department"].insert_one({
        "department_id": dept_id,
        "user_id": user_id
    })

    result = await repo.delete_user_repo(str(dept_id), str(user_id), {"user_id": str(ObjectId())})
    assert result["message"] == "User deleted Successfully"


@pytest.mark.asyncio
async def test_change_admin_role_repo(db):
    repo = DepartmentAdminRepository(db)

    dept_id = ObjectId()
    user_id = ObjectId()

    await db["user_department"].insert_one({
        "department_id": dept_id,
        "user_id": user_id,
        "role": "user"
    })

    result = await repo.change_admin_role_repo(str(dept_id), str(user_id), {"user_id": str(ObjectId())})
    assert result["message"] == "Role is updated successfully!"