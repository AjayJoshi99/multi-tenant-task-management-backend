import pytest
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

from app.services.auth_services import AuthServices
from app.exceptions.custome_exception_classes import (
    UserAlreadyExists,
    UserDoesNotExists,
    IncorrectPassword
)


@pytest.mark.asyncio
async def test_register_user_success():
    service = AuthServices(db_session=None)
    service.repository = AsyncMock()

    service.repository.check_user_exixtance.return_value = False
    service.repository.register_user_repository.return_value = {
        "message": "User registered successfully"
    }

    user_data = SimpleNamespace(
        email="ajay@test.com",
        name="ajay",
        password="12345678",
        confirmed_pass="12345678"
    )

    result = await service.register_user_service(user_data)

    assert result == {"message": "User registered successfully"}

    service.repository.check_user_exixtance.assert_called_once_with(user_data.email)
    service.repository.register_user_repository.assert_called_once_with(user_data)


@pytest.mark.asyncio
async def test_register_user_already_exists():
    service = AuthServices(db_session=None)
    service.repository = AsyncMock()

    service.repository.check_user_exixtance.return_value = True

    user_data = SimpleNamespace(
        email="ajay@test.com",
        name="ajay",
        password="12345678",
        confirmed_pass="12345678"
    )

    with pytest.raises(UserAlreadyExists) as exc:
        await service.register_user_service(user_data)

    assert exc.value.message == "User already exixts"
    assert exc.value.status_code == 409

    service.repository.check_user_exixtance.assert_called_once_with(user_data.email)
    service.repository.register_user_repository.assert_not_called()


@pytest.mark.asyncio
@patch("app.services.auth_services.verify_password")
async def test_login_user_success(mock_verify_password):
    service = AuthServices(db_session=None)
    service.repository = AsyncMock()

    service.repository.check_user_exixtance.return_value = True
    service.repository.get_hash_pass_repo.return_value = "hashed_password"
    service.repository.login_repo.return_value = {
        "access_token": "sample_access",
        "refresh_token": "sample_refresh",
        "token_type": "bearer"
    }

    mock_verify_password.return_value = True

    response = MagicMock()
    user_data = SimpleNamespace(
        username="ajay@test.com",
        password="12345678"
    )

    result = await service.login_user_service(response, user_data)

    assert result["access_token"] == "sample_access"
    assert result["token_type"] == "bearer"

    service.repository.check_user_exixtance.assert_called_once_with(user_data.username)
    service.repository.get_hash_pass_repo.assert_called_once_with(user_data.username)
    service.repository.login_repo.assert_called_once_with(response, user_data)
    mock_verify_password.assert_called_once_with("12345678", "hashed_password")


@pytest.mark.asyncio
async def test_login_user_not_exists():
    service = AuthServices(db_session=None)
    service.repository = AsyncMock()

    service.repository.check_user_exixtance.return_value = False

    response = MagicMock()
    user_data = SimpleNamespace(
        username="ajay@test.com",
        password="12345678"
    )

    with pytest.raises(UserDoesNotExists) as exc:
        await service.login_user_service(response, user_data)

    assert exc.value.message == "User does not exists"
    assert exc.value.status_code == 404

    service.repository.check_user_exixtance.assert_called_once_with(user_data.username)
    service.repository.get_hash_pass_repo.assert_not_called()
    service.repository.login_repo.assert_not_called()


@pytest.mark.asyncio
@patch("app.services.auth_services.verify_password")
async def test_login_user_incorrect_password(mock_verify_password):
    service = AuthServices(db_session=None)
    service.repository = AsyncMock()

    service.repository.check_user_exixtance.return_value = True
    service.repository.get_hash_pass_repo.return_value = "hashed_password"

    mock_verify_password.return_value = False

    response = MagicMock()
    user_data = SimpleNamespace(
        username="ajay@test.com",
        password="wrongpassword"
    )

    with pytest.raises(IncorrectPassword) as exc:
        await service.login_user_service(response, user_data)

    assert exc.value.message == "Password is incorrect"
    assert exc.value.status_code == 401

    service.repository.check_user_exixtance.assert_called_once_with(user_data.username)
    service.repository.get_hash_pass_repo.assert_called_once_with(user_data.username)
    service.repository.login_repo.assert_not_called()
    mock_verify_password.assert_called_once_with("wrongpassword", "hashed_password")