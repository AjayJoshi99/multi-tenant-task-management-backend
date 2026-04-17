from fastapi import HTTPException
from fastapi.testclient import TestClient
from unittest.mock import patch

from app.main import create_app
from app.dependencies.dependencies import get_current_user
from app.database.connections import get_db


app = create_app(testing=True)
client = TestClient(app)


def override_get_db():
    yield None


app.dependency_overrides[get_db] = override_get_db

def override_get_current_user():
    return {
        "username": "ajay",
        "user_id": "1",
        "email": "ajay@test.com",
        "is_manager": False,
        "exp": 1710000000,
        "type": "access"
    }


@patch("app.api.user_register_routes.AuthServices.register_user_service")
def test_register_user_success(mock_register):
    mock_register.return_value = {
        "message": "User registered successfully"
    }

    payload = {
        "name": "ajay",
        "email": "ajay@test.com",
        "password": "12345678",
        "confirmed_pass": "12345678"
    }

    response = client.post(
        "/app/api/v1/auth/register",
        json=payload
    )

    assert response.status_code == 200
    assert response.json()["message"] == "User registered successfully"


@patch("app.api.user_register_routes.AuthServices.register_user_service")
def test_register_user_already_exists(mock_register):
    mock_register.side_effect = HTTPException(
        status_code=400,
        detail="User already exists"
    )

    payload = {
        "name": "ajay",
        "email": "ajay@test.com",
        "password": "12345678",
        "confirmed_pass": "12345678"
    }

    response = client.post(
        "/app/api/v1/auth/register",
        json=payload
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "User already exists"


@patch("app.api.user_register_routes.AuthServices.login_user_service")
def test_login_success(mock_login):
    mock_login.return_value = {
        "access_token": "sample_access_token",
        "refresh_token": "sample_refresh_token",
        "token_type": "bearer"
    }

    response = client.post(
        "/app/api/v1/auth/login",
        data={
            "username": "ajay@test.com",
            "password": "12345678"
        }
    )

    assert response.status_code == 200
    assert response.json()["access_token"] == "sample_access_token"


@patch("app.api.user_register_routes.AuthServices.login_user_service")
def test_login_invalid_credentials(mock_login):
    mock_login.side_effect = HTTPException(
        status_code=401,
        detail="Invalid credentials"
    )

    response = client.post(
        "/app/api/v1/auth/login",
        data={
            "username": "ajay@test.com",
            "password": "wrongpass"
        }
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid credentials"


def test_me_success():
    app.dependency_overrides[get_current_user] = override_get_current_user

    response = client.get("/app/api/v1/auth/me")

    assert response.status_code == 200
    assert response.json()["username"] == "ajay"
    assert response.json()["email"] == "ajay@test.com"

    app.dependency_overrides.clear()
    app.dependency_overrides[get_db] = override_get_db


def test_me_unauthorized():
    app.dependency_overrides.clear()
    app.dependency_overrides[get_db] = override_get_db

    response = client.get("/app/api/v1/auth/me")

    assert response.status_code in [401, 403]