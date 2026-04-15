import time
from fastapi import Request
from datetime import datetime

from app.repositories.request_logging_repo import RequestLogging


async def log_requests_middleware(request: Request, call_next):

    endpoint = request.url.path
    method = request.method
    start_time = time.perf_counter()
    
    response = await call_next(request)
    
    execution_time = time.perf_counter() - start_time
    
    data = {
        "Endpoint" : endpoint,
        "Method" : method,
        "Status_code" : response.status_code,
        "response_time_ms" : execution_time,
        "Timestamp" : datetime.now()
    }

    obj = RequestLogging()
    await obj.inser_log_to_db(data)

    return response
