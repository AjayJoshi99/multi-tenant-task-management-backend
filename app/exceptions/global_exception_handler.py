from fastapi.responses import JSONResponse
from fastapi import Request
from datetime import datetime


def global_exception_handler(request : Request, exception : Exception):
    return JSONResponse(
        status_code= 500,
        content={
            "status" : "Failed",
            "message" : "Something went wrong",
            "Time" : datetime.now().isoformat()
        }
    )