from pymongo.asynchronous.database import AsyncDatabase
from fastapi import APIRouter, Depends
from typing import Annotated

from app.dependencies.dependencies import get_current_user
from app.database.connections import get_db
from app.services.deptartment_admin_services import DepartmentAdminServices
from app.schemas.department_admin_schemas import ListOfUsers, AddUserToClassResponse, GetUserResponse, DeleteUserResponse, ChangeRoleResponse

dept_admin_router = APIRouter()


@dept_admin_router.post("/add-users", response_model=AddUserToClassResponse)
async def add_user_to_department(department_id : str, user_ids : ListOfUsers , curr_user : Annotated[dict, Depends(get_current_user)], db : Annotated[AsyncDatabase , Depends(get_db)]):
    return await DepartmentAdminServices(db).add_user_to_department_service(department_id, user_ids, curr_user)


@dept_admin_router.get("/get-users", response_model=GetUserResponse)
async def get_department_employess(department_id, curr_user : Annotated[dict, Depends(get_current_user)], db : Annotated[AsyncDatabase , Depends(get_db)]):
    return await DepartmentAdminServices(db).get_all_department_users(department_id, [], curr_user)


@dept_admin_router.delete("/delete_user", response_model=DeleteUserResponse)
async def delete_user(department_id, user_id, curr_user : Annotated[dict, Depends(get_current_user)], db : Annotated[AsyncDatabase , Depends(get_db)]):
    return await DepartmentAdminServices(db).delete_user_service(department_id, user_id, curr_user)


@dept_admin_router.post("/change-role", response_model=ChangeRoleResponse)
async def change_role_to_admin(department_id, user_id, curr_user : Annotated[dict, Depends(get_current_user)], db : Annotated[AsyncDatabase , Depends(get_db)]):
    return await DepartmentAdminServices(db).change_admin_role(department_id, user_id, curr_user)