class BaseAppException(Exception):
    def __init__(self, message: str, status_code: int = 500):
        self.message = message
        self.status_code = status_code


class UserAlreadyExists(BaseAppException):
     def __init__(self, message: str):
        super().__init__(message, status_code=409)


class UserDoesNotExists(BaseAppException):
     def __init__(self, message: str):
        super().__init__(message, status_code=404)


class IncorrectPassword(BaseAppException):
     def __init__(self, message: str):
        super().__init__(message, status_code=401)


class InvalidSuperAdminCredentials(BaseAppException):
     def __init__(self, message: str):
        super().__init__(message, status_code=403)


class DepartmentAlreadyExists(BaseAppException):
     def __init__(self, message: str):
        super().__init__(message, status_code=409)


class NotAuthorized(BaseAppException):
     def __init__(self, message: str):
        super().__init__(message, status_code=403)


class DepartmentDoesNotExists(BaseAppException):
     def __init__(self, message: str):
        super().__init__(message, status_code=403)

class TaskDoesNotExists(BaseAppException):
    def __init__(self, message: str):
        super().__init__(message, status_code=403)