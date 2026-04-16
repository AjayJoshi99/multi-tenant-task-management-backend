from fastapi import APIRouter, Depends
from typing import Annotated
from pymongo.asynchronous.database import AsyncDatabase

from app.schemas.new_user_schemas import NewUserRequest, SuperAdminResponse
from app.services.super_admin_service import SuperAdminServices
from app.database.connections import get_db

super_admin_router = APIRouter()

@super_admin_router.post("/create-manager", response_model=SuperAdminResponse)
async def create_manager(new_user : NewUserRequest, super_admin_email : str, super_admin_password : str, db: Annotated[AsyncDatabase , Depends(get_db)] ):
    return await SuperAdminServices(db).super_admin_service(super_admin_email,super_admin_password, new_user)

