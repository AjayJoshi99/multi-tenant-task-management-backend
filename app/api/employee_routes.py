from fastapi import APIRouter, Depends
from pymongo.asynchronous.database import AsyncDatabase
from typing import Annotated

from app.services.employee_services import EmployeeServices
from app.schemas.employee_schemas import TaskRequest, TaskUpdate
from app.dependencies.dependencies import get_current_user
from app.database.connections import get_db


employee_router = APIRouter()


@employee_router.get("/get-departments")
async def get_departments_of_user(curr_user : Annotated[dict, Depends(get_current_user)], db : Annotated[AsyncDatabase , Depends(get_db)]):
    return await EmployeeServices(db).get_all_department_of_user_service(curr_user)


@employee_router.post("/create-task")
async def create_new_task(department_id, task_details : TaskRequest ,curr_user : Annotated[dict, Depends(get_current_user)], db : Annotated[AsyncDatabase , Depends(get_db)]):
    return await EmployeeServices(db).create_new_task_service(task_details, department_id, curr_user)


@employee_router.get("/get-tasks-department")
async def get_currently_department_tasks(department_id, curr_user : Annotated[dict, Depends(get_current_user)], db : Annotated[AsyncDatabase , Depends(get_db)]):
    return await EmployeeServices(db).get_department_tasks_service(department_id, curr_user)


@employee_router.get("/get-task-me")
async def get_currently_assigned_task(curr_user : Annotated[dict, Depends(get_current_user)], db : Annotated[AsyncDatabase , Depends(get_db)]):
    return await EmployeeServices(db).get_assigned_tasks_service(curr_user)


@employee_router.get("get-task/{task_id}")
async def get_task_by_id(task_id, department_id, curr_user : Annotated[dict, Depends(get_current_user)], db : Annotated[AsyncDatabase , Depends(get_db)]):
    return await EmployeeServices(db).get_task_by_id_service(task_id, department_id, curr_user)


@employee_router.put("/update-task")
async def update_task_by_id(department_id, task_details : TaskUpdate ,curr_user : Annotated[dict, Depends(get_current_user)], db : Annotated[AsyncDatabase , Depends(get_db)]):
    return await EmployeeServices(db).update_task_by_id(department_id, task_details, curr_user)


@employee_router.patch("/assign-task")
async def assign_task_to_user(task_id, department_id, user_id, curr_user : Annotated[dict, Depends(get_current_user)], db : Annotated[AsyncDatabase , Depends(get_db)]):
    return await EmployeeServices(db).assign_task_service(department_id, task_id, user_id, curr_user )


@employee_router.delete("/delete-tasks")
async def delete_task(task_id, department_id, curr_user : Annotated[dict, Depends(get_current_user)], db : Annotated[AsyncDatabase , Depends(get_db)]):
    return await EmployeeServices(db).delete_task_service(task_id, department_id, curr_user)