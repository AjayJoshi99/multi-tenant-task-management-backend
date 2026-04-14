from pydantic import BaseModel
from typing import List

class DepartmentSchema(BaseModel):
    department_name : str 
    description : str 
    
class ListOfUsers(BaseModel):
    user_ids : List[str]