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
@patch("app.services.auth_services.send_mail")
async def test_register_user_success(mock_send_mail):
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
    mock_send_mail.delay.assert_called_once_with(user_data.email)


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

    service.repository.check_user_exixtance.assert_called_once_with(user_data.email)
    service.repository.register_user_repository.assert_not_called()


@pytest.mark.asyncio
@patch("app.services.auth_services.verify_password")
@patch("app.services.auth_services.reset_failed_attempts")
@patch("app.services.auth_services.increment_failed_attempts")
@patch("app.services.auth_services.check_account_locked")
async def test_login_user_success(
    mock_check_lock,
    mock_increment,
    mock_reset,
    mock_verify_password
):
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

    mock_check_lock.assert_called_once_with(user_data.username)
    mock_reset.assert_called_once_with(user_data.username)
    mock_increment.assert_not_called()

    service.repository.check_user_exixtance.assert_called_once_with(user_data.username)
    service.repository.get_hash_pass_repo.assert_called_once_with(user_data.username)
    service.repository.login_repo.assert_called_once_with(response, user_data)
    mock_verify_password.assert_called_once_with("12345678", "hashed_password")

@pytest.mark.asyncio
@patch("app.services.auth_services.check_account_locked")
async def test_login_user_not_exists(mock_check_lock):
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

    mock_check_lock.assert_called_once_with(user_data.username)

    service.repository.get_hash_pass_repo.assert_not_called()
    service.repository.login_repo.assert_not_called()


@pytest.mark.asyncio
@patch("app.services.auth_services.check_account_locked")
async def test_login_account_locked(mock_check_lock):
    service = AuthServices(db_session=None)
    service.repository = AsyncMock()

    mock_check_lock.side_effect = Exception("Account locked")

    response = MagicMock()
    user_data = SimpleNamespace(
        username="ajay@test.com",
        password="12345678"
    )

    with pytest.raises(Exception) as exc:
        await service.login_user_service(response, user_data)

    assert "Account locked" in str(exc.value)

    service.repository.check_user_exixtance.assert_not_called()