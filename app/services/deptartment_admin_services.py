from app.exceptions.custome_exception_classes import DepartmentDoesNotExists
from app.repositories.department_admin_repository import DepartmentAdminRepository
from app.utils.permission_decorator import check_permission

class DepartmentAdminServices:
    def __init__(self, db_session):
        self.db = db_session
        self.repo = DepartmentAdminRepository(self.db)

    @check_permission
    async def add_user_to_department_service(self, department_id, user_ids, curr_user):
        
        if await self.repo.check_department_existance(department_id) :
            raise DepartmentDoesNotExists("Department does not Exists")
        
        return await self.repo.add_user_to_department_repo(department_id, user_ids, curr_user)
    
    @check_permission
    async def get_all_department_users(self, department_id, curr_user):
        
        if await self.repo.check_department_existance(department_id) :
            raise DepartmentDoesNotExists("Department does not Exists")
        
        return await self.repo.get_all_department_users_repo(department_id)
