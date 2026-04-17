from fastapi import HTTPException
from fastapi.testclient import TestClient
from unittest.mock import patch

from app.main import create_app
from app.database.connections import get_db


app = create_app(testing=True)
client = TestClient(app)


def override_get_db():
    yield None


app.dependency_overrides[get_db] = override_get_db


@patch("app.api.super_admin_routes.SuperAdminServices.super_admin_service")
def test_create_manager_success(mock_create):
    mock_create.return_value = {
        "message": "Manager created successfully"
    }

    payload = {
        "email": "manager@test.com"
    }

    response = client.post(
        "/create-manager",
        params={
            "super_admin_email": "admin@test.com",
            "super_admin_password": "admin123"
        },
        json=payload
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Manager created successfully"


@patch("app.api.super_admin_routes.SuperAdminServices.super_admin_service")
def test_create_manager_invalid_credentials(mock_create):
    mock_create.side_effect = HTTPException(
        status_code=403,
        detail="Invalid super admin credentials"
    )

    payload = {
        "email": "manager@test.com"
    }

    response = client.post(
        "/create-manager",
        params={
            "super_admin_email": "wrong@test.com",
            "super_admin_password": "wrongpass"
        },
        json=payload
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Invalid super admin credentials"