from pydantic import BaseModel

class DepartmentSchema(BaseModel):
    department_name : str 
    description : str 
    