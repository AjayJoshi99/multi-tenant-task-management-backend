from fastapi import APIRouter, Depends
from typing import Annotated
from pymongo.asynchronous.database import AsyncDatabase

from app.dependencies.dependencies import get_current_user
from app.schemas.manager_route_schemas import (DepartmentSchema, CreateDepartmentResponse, 
                                               GetDepartmentResponse, GetUserResponse, 
                                               AdminCreationResponse, DeleteDepartmentResponse)
from app.database.connections import get_db
from app.services.manager_services import ManagerServices
from app.dependencies.manager_permission import PermissionChecker


manager_router = APIRouter(dependencies=[Depends(PermissionChecker())])


@manager_router.post("/create-department", response_model=CreateDepartmentResponse)
async def create_department(department : DepartmentSchema, user_data : Annotated[dict, Depends(get_current_user)], db : Annotated[AsyncDatabase , Depends(get_db)]):
    return await ManagerServices(db).create_department_service(department, user_data)


@manager_router.get("/get-departments", response_model=GetDepartmentResponse)
async def get_all_department(user_data : Annotated[dict, Depends(get_current_user)], db : Annotated[AsyncDatabase , Depends(get_db)]):
    return await ManagerServices(db).get_all_departments(user_data)


@manager_router.get("/get-users", response_model=GetUserResponse)
async def get_all_users(user_data : Annotated[dict, Depends(get_current_user)], db : Annotated[AsyncDatabase , Depends(get_db)]):
    return await ManagerServices(db).get_all_users_service(user_data)


@manager_router.post("/add-admin", response_model=AdminCreationResponse)
async def add_admin_to_department(department_id : str, user_id : str, curr_user : Annotated[dict, Depends(get_current_user)], db : Annotated[AsyncDatabase , Depends(get_db)]):
    return await ManagerServices(db).add_admin_to_department_service(department_id, user_id, curr_user)


@manager_router.delete("/delete-department", response_model=DeleteDepartmentResponse)
async def delete_department(department_id : str, curr_user : Annotated[dict, Depends(get_current_user)], db : Annotated[AsyncDatabase , Depends(get_db)]):
    return await ManagerServices(db).delete_department_service(department_id, curr_user)


@manager_router.post("/change-role")
async def change_role_to_user(department_id : str,  user_id : str, curr_user : Annotated[dict, Depends(get_current_user)], db : Annotated[AsyncDatabase , Depends(get_db)] ):
    return await ManagerServices(db).update_role_to_user_service(department_id, user_id, curr_user)