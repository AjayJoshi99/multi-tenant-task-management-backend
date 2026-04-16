from pydantic import BaseModel
from typing import List


class ListOfUsers(BaseModel):
    user_ids : List[str]


class AddUserToClassResponse(BaseModel):
    message : str 
    added_users : List[str | None]
    wrong_id_users : List[str | None]
    already_exists_users : List[str | None]


class Users(BaseModel):
    user_email : str
    user_name : str
    is_active : str | bool
    role : str 


class GetUserResponse(BaseModel):
    users : List[Users]


class DeleteUserResponse(BaseModel):
    message : str 


class ChangeRoleResponse(BaseModel):
    message : str