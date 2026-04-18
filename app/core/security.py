from passlib.context import CryptContext
from jose import jwt 
from datetime import datetime , timedelta, timezone

from app.core.config import settings
from app.utils.function_logging import log_function


password_context = CryptContext(schemes=[settings.PASS_HASHING_ALGORITHM])


@log_function
def get_hashed_password(password: str) -> str:
    hashed = password_context.hash(password)
    return hashed


@log_function
def verify_password(password: str, hashed_pass: str) -> bool:
    return password_context.verify(password, hashed_pass)


@log_function
def create_access_token(payload : dict, expires_delta: int = None):
    expires_delta = datetime.now() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    payload.update({"exp": expires_delta})
    payload.update({"type": "access"})
    encoded_jwt = jwt.encode(payload, settings.ACCESS_SECRET_KEY, settings.ENCRYPTION_ALGO)
    return encoded_jwt


@log_function
def create_refresh_token(payload : dict, expires_delta: int = None):
    expires_delta = datetime.now() + timedelta(minutes=settings.REFRESH_TOKEN_EXPIRE_MINUTES)
    payload.update({"exp": expires_delta})
    payload.update({"type": "refresh"})
    encoded_jwt = jwt.encode(payload, settings.REFRESH_SECRET_KEY, settings.ENCRYPTION_ALGO)
    return encoded_jwt


@log_function
def decode_refresh_token(token : str):
    data = jwt.decode(token, settings.REFRESH_SECRET_KEY, algorithms=[settings.ENCRYPTION_ALGO])
    return data


@log_function
def create_verification_token(email: str):
    payload = {"sub": email}
    encoded_jwt = jwt.encode(payload, settings.ACCESS_SECRET_KEY, settings.ENCRYPTION_ALGO)
    return encoded_jwt


@log_function
def decode_verification_token(token: str):
    data = jwt.decode(token, settings.ACCESS_SECRET_KEY, algorithms=[settings.ENCRYPTION_ALGO])
    return data