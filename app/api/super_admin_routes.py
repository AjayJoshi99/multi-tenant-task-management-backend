from fastapi import APIRouter
from app.schemas.new_user_schemas import NewUserRequest

super_admin_router = APIRouter()

@super_admin_router.post("/create-manager/{super_admin_email}/{super_admin_password}")
async def create_manager(new_user : NewUserRequest, super_admin_email : str, super_admin_password : str ):
    print(new_user)
    return {"message": "success"}

