from fastapi import HTTPException
from fastapi.testclient import TestClient
from unittest.mock import patch

from app.main import create_app
from app.dependencies.dependencies import get_current_user
from app.database.connections import get_db
from app.dependencies.manager_permission import PermissionChecker


app = create_app(testing=True)
client = TestClient(app)


def override_get_db():
    yield None


def override_get_current_user():
    return {
        "username": "ajay",
        "user_id": "1",
        "email": "ajay@test.com",
        "is_manager": True,
        "exp": 1710000000,
        "type": "access"
    }


def override_permission():
    return True


app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[get_current_user] = override_get_current_user
app.dependency_overrides[PermissionChecker] = override_permission


@patch("app.api.manager_routes.ManagerServices.create_department_service")
def test_create_department_success(mock_create):
    mock_create.return_value = {
        "message": "Department created successfully"
    }

    payload = {
        "department_name": "Engineering",
        "description": "Handles software development"
    }

    response = client.post(
        "/app/api/v1/manager/create-department",
        json=payload
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Department created successfully"


@patch("app.api.manager_routes.ManagerServices.create_department_service")
def test_create_department_already_exists(mock_create):
    mock_create.side_effect = HTTPException(
        status_code=409,
        detail="Department already exists"
    )

    payload = {
        "department_name": "Engineering",
        "description": "Handles software development"
    }

    response = client.post(
        "/app/api/v1/manager/create-department",
        json=payload
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "Department already exists"


@patch("app.api.manager_routes.ManagerServices.get_all_departments")
def test_get_departments_success(mock_get):
    mock_get.return_value = {
        "departments": [
            {
                "department_id": "1",
                "department_name": "Engineering",
                "description": "Handles software development",
                "created_at": "2026-04-16",
                "is_active": True,
                "created_by": "1"
            }
        ]
    }

    response = client.get("/app/api/v1/manager/get-departments")

    assert response.status_code == 200
    assert len(response.json()["departments"]) == 1


@patch("app.api.manager_routes.ManagerServices.get_all_departments")
def test_get_departments_empty(mock_get):
    mock_get.return_value = {
        "departments": []
    }

    response = client.get("/app/api/v1/manager/get-departments")

    assert response.status_code == 200
    assert response.json()["departments"] == []


@patch("app.api.manager_routes.ManagerServices.get_all_users_service")
def test_get_users_success(mock_users):
    mock_users.return_value = {
        "users": [
            {
                "user_id": "1",
                "name": "Ajay",
                "email": "ajay@test.com",
                "is_active": True,
                "verified": True
            }
        ]
    }

    response = client.get("/app/api/v1/manager/get-users")

    assert response.status_code == 200
    assert len(response.json()["users"]) == 1


@patch("app.api.manager_routes.ManagerServices.get_all_users_service")
def test_get_users_empty(mock_users):
    mock_users.return_value = {
        "users": []
    }

    response = client.get("/app/api/v1/manager/get-users")

    assert response.status_code == 200
    assert response.json()["users"] == []


@patch("app.api.manager_routes.ManagerServices.add_admin_to_department_service")
def test_add_admin_success(mock_add_admin):
    mock_add_admin.return_value = {
        "message": "Admin added successfully"
    }

    response = client.post(
        "/app/api/v1/manager/add-admin",
        params={
            "department_id": "dept1",
            "user_id": "user1"
        }
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Admin added successfully"


@patch("app.api.manager_routes.ManagerServices.add_admin_to_department_service")
def test_add_admin_invalid_user(mock_add_admin):
    mock_add_admin.side_effect = HTTPException(
        status_code=404,
        detail="User not found"
    )

    response = client.post(
        "/app/api/v1/manager/add-admin",
        params={
            "department_id": "dept1",
            "user_id": "user1"
        }
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"


@patch("app.api.manager_routes.ManagerServices.delete_department_service")
def test_delete_department_success(mock_delete):
    mock_delete.return_value = {
        "message": "Department deleted successfully"
    }

    response = client.delete(
        "/app/api/v1/manager/delete-department",
        params={
            "department_id": "dept1"
        }
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Department deleted successfully"


@patch("app.api.manager_routes.ManagerServices.delete_department_service")
def test_delete_department_not_found(mock_delete):
    mock_delete.side_effect = HTTPException(
        status_code=404,
        detail="Department not found"
    )

    response = client.delete(
        "/app/api/v1/manager/delete-department",
        params={
            "department_id": "dept1"
        }
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Department not found"