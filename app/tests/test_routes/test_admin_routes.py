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


def override_get_current_user():
    return {
        "username": "ajay",
        "user_id": "1",
        "email": "ajay@test.com",
        "is_manager": True,
        "exp": 1710000000,
        "type": "access"
    }


app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[get_current_user] = override_get_current_user


@patch("app.api.department_admin_routes.DepartmentAdminServices.add_user_to_department_service")
def test_add_users_success(mock_add):
    mock_add.return_value = {
        "message": "Users added successfully",
        "added_users": ["1", "2"],
        "wrong_id_users": [],
        "already_exists_users": []
    }

    payload = {
        "user_ids": ["1", "2"]
    }

    response = client.post(
        "/app/api/v1/admin/add-users",
        params={"department_id": "dept1"},
        json=payload
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Users added successfully"


@patch("app.api.department_admin_routes.DepartmentAdminServices.add_user_to_department_service")
def test_add_users_invalid_ids(mock_add):
    mock_add.return_value = {
        "message": "Users processed",
        "added_users": [],
        "wrong_id_users": ["10"],
        "already_exists_users": []
    }

    payload = {
        "user_ids": ["10"]
    }

    response = client.post(
        "/app/api/v1/admin/add-users",
        params={"department_id": "dept1"},
        json=payload
    )

    assert response.status_code == 200
    assert response.json()["wrong_id_users"] == ["10"]


@patch("app.api.department_admin_routes.DepartmentAdminServices.get_all_department_users")
def test_get_department_users_success(mock_get):
    mock_get.return_value = {
        "users": [
            {
                "user_email": "ajay@test.com",
                "user_name": "Ajay",
                "is_active": True,
                "role": "employee"
            }
        ]
    }

    response = client.get(
        "/app/api/v1/admin/get-users",
        params={"department_id": "dept1"}
    )

    assert response.status_code == 200
    assert len(response.json()["users"]) == 1


@patch("app.api.department_admin_routes.DepartmentAdminServices.get_all_department_users")
def test_get_department_users_empty(mock_get):
    mock_get.return_value = {
        "users": []
    }

    response = client.get(
        "/app/api/v1/admin/get-users",
        params={"department_id": "dept1"}
    )

    assert response.status_code == 200
    assert response.json()["users"] == []


@patch("app.api.department_admin_routes.DepartmentAdminServices.delete_user_service")
def test_delete_user_success(mock_delete):
    mock_delete.return_value = {
        "message": "User deleted successfully"
    }

    response = client.delete(
        "/app/api/v1/admin/delete_user",
        params={
            "department_id": "dept1",
            "user_id": "user1"
        }
    )

    assert response.status_code == 200
    assert response.json()["message"] == "User deleted successfully"


@patch("app.api.department_admin_routes.DepartmentAdminServices.delete_user_service")
def test_delete_user_not_found(mock_delete):
    mock_delete.side_effect = HTTPException(
        status_code=404,
        detail="User not found"
    )

    response = client.delete(
        "/app/api/v1/admin/delete_user",
        params={
            "department_id": "dept1",
            "user_id": "user1"
        }
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"


@patch("app.api.department_admin_routes.DepartmentAdminServices.change_admin_role")
def test_change_role_success(mock_change):
    mock_change.return_value = {
        "message": "Role updated successfully"
    }

    response = client.post(
        "/app/api/v1/admin/change-role",
        params={
            "department_id": "dept1",
            "user_id": "user1"
        }
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Role updated successfully"


@patch("app.api.department_admin_routes.DepartmentAdminServices.change_admin_role")
def test_change_role_invalid_user(mock_change):
    mock_change.side_effect = HTTPException(
        status_code=404,
        detail="User not found"
    )

    response = client.post(
        "/app/api/v1/admin/change-role",
        params={
            "department_id": "dept1",
            "user_id": "user1"
        }
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"