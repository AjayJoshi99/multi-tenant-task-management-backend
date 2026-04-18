from fastapi import HTTPException
from app.core.redis_setup import redis_server

def check_account_locked( email: str):
    key =  f"account_lock:{email}"
    attempts =  redis_server.get(key)
    
    if attempts and int(attempts) >= 3:
        ttl = redis_server.ttl(key)
        raise HTTPException(status_code=429, detail=f"Account locked. Try again after {ttl} seconds")


def increment_failed_attempts(email: str):
    key =  f"account_lock:{email}"
    attempts = redis_server.incr(key)
    
    if attempts == 1:
        redis_server.expire(key, 900) 

    return attempts

def reset_failed_attempts(email: str):
    key =  f"account_lock:{email}"
    redis_server.delete(key)