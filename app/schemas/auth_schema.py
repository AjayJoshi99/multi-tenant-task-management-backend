from pydantic import BaseModel

class RegisteResponse(BaseModel):
    message : str 

class LoginResponse(BaseModel):
    access_token : str
    refresh_token : str
    token_type : str

class MeResponse(BaseModel):
    username : str
    user_id: str
    email : str
    is_manager : bool
    exp : int
    type : str