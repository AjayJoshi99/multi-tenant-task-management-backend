from pydantic import BaseModel, model_validator, Field, EmailStr

class NewUserRequest(BaseModel):
    email : str 

class UserRegister(BaseModel):
    name : str 
    email : EmailStr 
    password : str = Field(min_length=8)
    confirmed_pass : str 
    
    @model_validator(mode='after')
    def confirm_pass(self):
        if self.password != self.confirmed_pass :
            raise ValueError('Passwords do not match')
        return self


class SuperAdminResponse(BaseModel):
    message : str
