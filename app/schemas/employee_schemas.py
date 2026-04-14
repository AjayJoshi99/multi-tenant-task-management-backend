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

