from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse

from app.core.redis_setup import redis_server


async def rate_limiter_using_redis(request : Request, next_call):
    try : 
        client_ip = request.client.host

        key = f"rate_limit:{client_ip}"

        count = redis_server.incr(key)

        if count == 1:
            redis_server.expire(key, 10)

        if count > 10000 :
            raise HTTPException(status_code=429, detail="Too many request, Please try again later")

        return await next_call(request) 
    
    except HTTPException as e:
        return JSONResponse(
            status_code=e.status_code,
            content={"detail": e.detail}
        )
