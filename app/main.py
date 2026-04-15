from fastapi import FastAPI

from app.api.super_admin_routes import super_admin_router
from app.api.user_register_routes import auth_router
from app.api.manager_routes import manager_router
from app.api.department_admin_routes import dept_admin_router
from app.api.employee_routes import employee_router

from app.exceptions.custome_exception_classes import BaseAppException
from app.exceptions.custome_exception_handler import custom_exception_handler
from app.exceptions.global_exception_handler import global_exception_handler

from app.middleware.logging_middleware import log_requests_middleware
from app.middleware.rate_limiting_middleware import rate_limiter_using_redis



def create_app(testing = False):
    
    app = FastAPI()

    app.add_exception_handler(BaseAppException, custom_exception_handler)
    app.add_exception_handler(Exception, global_exception_handler)

    if not testing : 
        # app.middleware("http")(log_requests_middleware)
        app.middleware("http")(rate_limiter_using_redis)

    @app.get("/")
    def default_route():
        return {"mesasge" : "Welcome to Multi-Tenant Task Board"}

    app.include_router(super_admin_router, tags=["Super Admin Routes"])
    app.include_router(auth_router, tags=["Auth Routes"], prefix="/app/api/v1/auth")
    app.include_router(manager_router, tags=["Manager Routes"], prefix="/app/api/v1/manager")
    app.include_router(dept_admin_router, tags=['Department Admin Routes'], prefix="/app/api/v1/admin")
    app.include_router(employee_router, tags=["Employee Router"], prefix="/app/api/v1/employee")

    return app

app = create_app()