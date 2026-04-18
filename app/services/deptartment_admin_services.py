from app.exceptions.custome_exception_classes import DepartmentDoesNotExists
from app.repositories.department_admin_repository import DepartmentAdminRepository
from app.utils.permission_decorator import check_permission
from app.utils.function_logging import log_function

class DepartmentAdminServices:
    def __init__(self, db_session):
        self.db = db_session
        self.repo = DepartmentAdminRepository(self.db)

    @check_permission
    @log_function
    async def add_user_to_department_service(self, department_id : str, user_ids : list, curr_user : dict):
        """ THis function will add user to department if the user is not already part of the department"""
        
        if not await self.repo.check_department_existance(department_id) :
            raise DepartmentDoesNotExists("Department does not Exists")
        
        return await self.repo.add_user_to_department_repo(department_id, user_ids, curr_user)
    
    @check_permission
    @log_function
    async def get_all_department_users(self, department_id : str, user_ids : list, curr_user : dict ):
        """ This function will return all the users of the department with their details """
        
        if not await self.repo.check_department_existance(department_id) :
            raise DepartmentDoesNotExists("Department does not Exists")
        
        return await self.repo.get_all_department_users_repo(department_id)

    @check_permission
    @log_function
    async def delete_user_service(self, department_id : str, user_id : str, curr_user : dict):
        """ This function will delete user from the department if the user is part of the department """

        if not await self.repo.check_department_existance(department_id) :
            raise DepartmentDoesNotExists("Department does not Exists")
        
        return await self.repo.delete_user_repo(department_id, user_id, curr_user)
    
    @check_permission
    @log_function
    async def change_admin_role(self, department_id : str, user_id : str, curr_user : dict):
        """ THis function will change the role of the user to admin if the user is part of the department """

        if not await self.repo.check_department_user_existance(department_id, user_id):
            raise  DepartmentDoesNotExists("Department or User does not Exists")
        
        return await self.repo.change_admin_role_repo(department_id, user_id, curr_user)