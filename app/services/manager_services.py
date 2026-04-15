
from app.repositories.manager_repository import ManagerRepository
from app.exceptions.custome_exception_classes import DepartmentAlreadyExists, DepartmentDoesNotExists, UserDoesNotExists, UserAlreadyExists

class ManagerServices:
    def __init__(self, db_session):
        self.db = db_session 
        self.repo = ManagerRepository(self.db)

    async def create_department_service(self, department, user_data):

        if await self.repo.check_department_exixtance(department.department_name) :
            raise DepartmentAlreadyExists("Department alreayd Exists")
        
        return await self.repo.add_department_repo(department, user_data)
    
    async def get_all_users_service(self, user_data):
        return await self.repo.get_all_users()

    async def get_all_departments(self, user_data):
        return await self.repo.get_all_departments_repo()
    
    async def add_admin_to_department_service(self, department_id, user_id, curr_user):

        data = await self.repo.check_user_department_existance(department_id, user_id)
        
        if not data['department']:
            raise DepartmentDoesNotExists("Invalid Department ID")
        
        if not data['user']:
            raise UserDoesNotExists("User does not exists")
        
        if data['user_department']:
            raise UserAlreadyExists("This user is already Admin in this department")
        
        return await self.repo.add_admin_to_department_repo(department_id, user_id, curr_user)
    
    async def delete_department_service(self, department_id, curr_user):
        data = await self.repo.check_user_department_existance(department_id, curr_user['user_id'])

        if not data['department']:
            raise DepartmentDoesNotExists("Invalid Department ID")

        return await self.repo.delete_department_repo(department_id, curr_user)
    
    async def change_admin_role(self, department_id, user_id, curr_user):
        return await self.repo.change_admin_role_repo(department_id, user_id, curr_user)