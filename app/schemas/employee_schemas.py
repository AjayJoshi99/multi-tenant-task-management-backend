from pydantic import BaseModel, Field
from datetime import datetime, timedelta
from typing import Any, List

class TaskRequest(BaseModel):
    title : str 
    description : str 
    priority : str 
    assign_ids : List[str]
    custom_field : dict[str, Any] = Field(
        json_schema_extra={"additionalProperties": False}
    )
    due_date : datetime =  Field(default_factory=lambda: datetime.now() + timedelta(minutes=60)) 


class TaskUpdate(BaseModel):
    task_id : str
    title : str
    description : str
    status : str 
    priority : str
    custome_fields : dict[str, Any] = Field(
        json_schema_extra={"additionalProperties": False}
    )
    due_date : datetime =  Field(default_factory=lambda: datetime.now() + timedelta(minutes=60)) 


class Departments(BaseModel):
    department_id : str
    department_name : str
    description : str
    created_at : Any 
    is_active : str | bool


class GetDepartmentsResponse(BaseModel):
    departments : List[Departments]


class CreateTaskResponse(BaseModel):
    message : str
    task_id : str 
    task : dict[str, Any]
    Assigned_ids : List[str | None]
    Invalid_ids : List[str | None]


class TaskSchema(BaseModel):
    title : str
    description : str 
    department_id : str
    status : str
    custome_fields : Any
    due_date : datetime | str
    priority : str 
    created_by : str
    created_at : datetime | str
    Updated_at : datetime | str
    updated_by : str
    is_active : str | bool


class UpdateTask(BaseModel):
    message : str


class DeleteTask(BaseModel):
    message: str