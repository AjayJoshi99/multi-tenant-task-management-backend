import pytest
import pytest_asyncio
from fastapi import Response
from types import SimpleNamespace
from pymongo import AsyncMongoClient

from app.core.config import settings
from app.repositories.auth_repository import AuthRepository


@pytest_asyncio.fixture
async def db():
    client = AsyncMongoClient(settings.MONGODB_DEVELOPMENT_URL)
    database = client[settings.TESTING_DATABASE_NAME]

    await database["users"].delete_many({})

    yield database

    await database["users"].delete_many({})
    client.close()


@pytest.mark.asyncio
async def test_check_user_exixtance_true(db):
    repo = AuthRepository(db)

    await db["users"].insert_one({
        "name": "ajay",
        "email": "ajay@test.com",
        "hashed_pass": "hashed_password",
        "is_manager": False
    })

    result = await repo.check_user_exixtance("ajay@test.com")

    assert result is True


@pytest.mark.asyncio
async def test_check_user_exixtance_false(db):
    repo = AuthRepository(db)

    result = await repo.check_user_exixtance("nouser@test.com")

    assert result is False


@pytest.mark.asyncio
async def test_get_hash_pass_repo_success(db):
    repo = AuthRepository(db)

    await db["users"].insert_one({
        "name": "ajay",
        "email": "ajay@test.com",
        "hashed_pass": "sample_hash",
        "is_manager": False
    })

    result = await repo.get_hash_pass_repo("ajay@test.com")

    assert result == "sample_hash"


@pytest.mark.asyncio
async def test_register_user_repository_success(db):
    repo = AuthRepository(db)

    user_data = SimpleNamespace(
        name="ajay",
        email="ajay@test.com",
        password="12345678"
    )

    result = await repo.register_user_repository(user_data)

    saved_user = await db["users"].find_one({"email": "ajay@test.com"})

    assert result["message"] == "user registerd!!!"
    assert saved_user is not None
    assert saved_user["name"] == "ajay"
    assert saved_user["email"] == "ajay@test.com"
    assert saved_user["is_manager"] is False
    assert saved_user["is_active"] is True
    assert saved_user["verified"] is False


@pytest.mark.asyncio
async def test_login_repo_success(db):
    repo = AuthRepository(db)

    await db["users"].insert_one({
        "name": "ajay",
        "email": "ajay@test.com",
        "hashed_pass": "hashed_password",
        "is_manager": False,
        "verified": True
    })

    response = Response()

    user_data = SimpleNamespace(
        username="ajay@test.com"
    )

    result = await repo.login_repo(response, user_data)

    assert "access_token" in result
    assert "refresh_token" in result
    assert result["token_type"] == "bearer"
    assert response.headers.get("set-cookie") is not None