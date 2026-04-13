from fastapi import APIRouter, Depends
from typing import Annotated
from pymongo.asynchronous.database import AsyncDatabase

from app.dependencies.dependencies import get_current_user
from app.schemas.manager_route_schemas import DepartmentSchema
from app.database.connections import get_db
from app.services.manager_services import ManagerServices

manager_router = APIRouter()

@manager_router.post("/create-department")
async def create_department(department : DepartmentSchema, user_data : Annotated[dict, Depends(get_current_user)], db : Annotated[AsyncDatabase , Depends(get_db)]):
    return await ManagerServices(db).create_department_service(department, user_data)