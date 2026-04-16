from pydantic import BaseModel
from typing import List


class DepartmentSchema(BaseModel):
    department_name : str 
    description : str 
    

class ListOfUsers(BaseModel):
    user_ids : List[str]


class CreateDepartmentResponse(BaseModel):
    message : str 


class DepartmetentSchema(BaseModel):
    department_id : str
    department_name : str
    description : str 
    created_at : str
    is_active : bool | str
    created_by : str


class GetDepartmentResponse(BaseModel):
    departments : List[DepartmetentSchema]


class Users(BaseModel):
    user_id : str 
    name : str
    email : str
    is_active : str | bool
    verified : str | bool


class GetUserResponse(BaseModel):
    users : List[Users]


class AdminCreationResponse(BaseModel):
    message : str


class DeleteDepartmentResponse(BaseModel):
    message : str