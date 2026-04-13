
from app.repositories.manager_repository import ManagerRepository
from app.exceptions.custome_exception_classes import DepartmentAlreadyExists

class ManagerServices:
    def __init__(self, db_session):
        self.db = db_session 
        self.repo = ManagerRepository(self.db)

    async def create_department_service(self, department, user_data):

        if await self.repo.check_department_exixtance(department.department_name) :
            raise DepartmentAlreadyExists("Department alreayd Exists")
        return await self.repo.add_department_repo(department, user_data)