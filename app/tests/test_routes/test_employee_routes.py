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
        "is_manager": False,
        "exp": 1710000000,
        "type": "access"
    }


app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[get_current_user] = override_get_current_user


@patch("app.api.employee_routes.EmployeeServices.get_all_department_of_user_service")
def test_get_departments_success(mock_get):
    mock_get.return_value = {
        "departments": [
            {
                "department_id": "dept1",
                "department_name": "Engineering",
                "description": "Handles backend",
                "created_at": "2026-04-16",
                "is_active": True
            }
        ]
    }

    response = client.get("/app/api/v1/employee/get-departments")

    assert response.status_code == 200
    assert len(response.json()["departments"]) == 1


@patch("app.api.employee_routes.EmployeeServices.get_all_department_of_user_service")
def test_get_departments_empty(mock_get):
    mock_get.return_value = {"departments": []}

    response = client.get("/app/api/v1/employee/get-departments")

    assert response.status_code == 200
    assert response.json()["departments"] == []


@patch("app.api.employee_routes.EmployeeServices.create_new_task_service")
def test_create_task_success(mock_create):
    mock_create.return_value = {
        "message": "Task created",
        "task_id": "task1",
        "task": {
            "title": "Fix API",
            "description": "Fix login bug"
        },
        "Assigned_ids": ["1"],
        "Invalid_ids": []
    }

    payload = {
        "title": "Fix API",
        "description": "Fix login bug",
        "priority": "high",
        "assign_ids": ["1"],
        "custom_field": {},
        "due_date": "2026-04-16T12:00:00"
    }

    response = client.post(
        "/app/api/v1/employee/create-task",
        params={"department_id": "dept1"},
        json=payload
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Task created"


@patch("app.api.employee_routes.EmployeeServices.create_new_task_service")
def test_create_task_invalid_user(mock_create):
    mock_create.side_effect = HTTPException(
        status_code=404,
        detail="Invalid assigned user"
    )

    payload = {
        "title": "Fix API",
        "description": "Fix login bug",
        "priority": "high",
        "assign_ids": ["99"],
        "custom_field": {},
        "due_date": "2026-04-16T12:00:00"
    }

    response = client.post(
        "/app/api/v1/employee/create-task",
        params={"department_id": "dept1"},
        json=payload
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Invalid assigned user"


@patch("app.api.employee_routes.EmployeeServices.get_department_tasks_service")
def test_get_department_tasks_success(mock_get):
    mock_get.return_value = []

    response = client.get(
        "/app/api/v1/employee/get-tasks-department",
        params={"department_id": "dept1"}
    )

    assert response.status_code == 200
    assert response.json() == []


@patch("app.api.employee_routes.EmployeeServices.get_department_tasks_service")
def test_get_department_tasks_with_data(mock_get):
    mock_get.return_value = [
        {
            "title": "Fix Bug",
            "description": "Fix auth issue",
            "department_id": "dept1",
            "status": "pending",
            "custome_fields": {},
            "due_date": "2026-04-16T12:00:00",
            "priority": "high",
            "created_by": "1",
            "created_at": "2026-04-16T10:00:00",
            "Updated_at": "2026-04-16T11:00:00",
            "updated_by": "1",
            "is_active": True
        }
    ]

    response = client.get(
        "/app/api/v1/employee/get-tasks-department",
        params={"department_id": "dept1"}
    )

    assert response.status_code == 200
    assert len(response.json()) == 1


@patch("app.api.employee_routes.EmployeeServices.get_assigned_tasks_service")
def test_get_my_tasks_success(mock_get):
    mock_get.return_value = []

    response = client.get("/app/api/v1/employee/get-task-me")

    assert response.status_code == 200
    assert response.json() == []


@patch("app.api.employee_routes.EmployeeServices.get_assigned_tasks_service")
def test_get_my_tasks_with_data(mock_get):
    mock_get.return_value = [
        {
            "title": "Task 1",
            "description": "desc",
            "department_id": "dept1",
            "status": "pending",
            "custome_fields": {},
            "due_date": "2026-04-16T12:00:00",
            "priority": "high",
            "created_by": "1",
            "created_at": "2026-04-16T10:00:00",
            "Updated_at": "2026-04-16T11:00:00",
            "updated_by": "1",
            "is_active": True
        }
    ]

    response = client.get("/app/api/v1/employee/get-task-me")

    assert response.status_code == 200
    assert len(response.json()) == 1


@patch("app.api.employee_routes.EmployeeServices.update_task_by_id")
def test_update_task_success(mock_update):
    mock_update.return_value = {
        "title": "Updated Task",
        "description": "Updated",
        "department_id": "dept1",
        "status": "done",
        "custome_fields": {},
        "due_date": "2026-04-16T12:00:00",
        "priority": "high",
        "created_by": "1",
        "created_at": "2026-04-16T10:00:00",
        "Updated_at": "2026-04-16T11:00:00",
        "updated_by": "1",
        "is_active": True
    }

    payload = {
        "task_id": "task1",
        "title": "Updated Task",
        "description": "Updated",
        "status": "done",
        "priority": "high",
        "custome_fields": {},
        "due_date": "2026-04-16T12:00:00"
    }

    response = client.put(
        "/app/api/v1/employee/update-task",
        params={"department_id": "dept1"},
        json=payload
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Updated Task"


@patch("app.api.employee_routes.EmployeeServices.delete_task_service")
def test_delete_task_success(mock_delete):
    mock_delete.return_value = {"message": "Task deleted"}

    response = client.delete(
        "/app/api/v1/employee/delete-tasks",
        params={
            "task_id": "task1",
            "department_id": "dept1"
        }
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Task deleted"


@patch("app.api.employee_routes.EmployeeServices.delete_task_service")
def test_delete_task_not_found(mock_delete):
    mock_delete.side_effect = HTTPException(
        status_code=404,
        detail="Task not found"
    )

    response = client.delete(
        "/app/api/v1/employee/delete-tasks",
        params={
            "task_id": "task1",
            "department_id": "dept1"
        }
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"