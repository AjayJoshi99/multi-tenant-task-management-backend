from fastapi import APIRouter, Depends, Response
from typing import Annotated
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer

from pymongo.asynchronous.database import AsyncDatabase

from app.schemas.new_user_schemas import UserRegister

from app.services.auth_services import AuthServices

from app.database.connections import get_db
from app.dependencies.dependencies import get_current_user



auth_router = APIRouter()

@auth_router.post("/register")
async def register_user(new_user : UserRegister, db_session : Annotated[AsyncDatabase , Depends(get_db)]):
    return await AuthServices(db_session).register_user_service(new_user)


@auth_router.post("/login")
async def login_user(form_data: Annotated[OAuth2PasswordRequestForm, Depends()], db :Annotated[ AsyncDatabase , Depends(get_db)], response : Response):
    return await AuthServices(db).login_user_service(response, form_data) 


@auth_router.get("/me")
async def get_current_user_route(user :Annotated[dict, Depends(get_current_user)]):
    return user