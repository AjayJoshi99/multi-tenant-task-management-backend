from fastapi.security import OAuth2PasswordBearer
from typing import Annotated
from fastapi import Depends, HTTPException
from jose import jwt 
from fastapi import HTTPException

from app.core.config import settings

oauth_schema = OAuth2PasswordBearer(tokenUrl="/app/api/v1/auth/login")

def get_current_user(token : Annotated[ str, Depends(oauth_schema)]):
    data = jwt.decode(token, settings.ACCESS_SECRET_KEY, algorithms=[settings.ENCRYPTION_ALGO])
    
    if data['verified'] == False:
        raise HTTPException(status_code=400, detail="Email is not verified")
    
    return data