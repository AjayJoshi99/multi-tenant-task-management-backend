from fastapi.responses import JSONResponse
from fastapi import Request
from datetime import datetime

from app.exceptions.custome_exception_classes import BaseAppException


def custom_exception_handler(request : Request, exception : BaseAppException):
    return JSONResponse(
        status_code= exception.status_code,
        content={
            "status" : "Failed",
            "message" : exception.message,
            "Time" : datetime.now().isoformat()
        }
    )