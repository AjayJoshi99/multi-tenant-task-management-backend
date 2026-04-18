
from app.repositories.manager_repository import ManagerRepository
from app.utils.function_logging import log_function
from app.exceptions.custome_exception_classes import DepartmentAlreadyExists, DepartmentDoesNotExists, UserDoesNotExists, UserAlreadyExists

class ManagerServices:
    def __init__(self, db_session):
        self.db = db_session 
        self.repo = ManagerRepository(self.db)

    @log_function
    async def create_department_service(self, department : dict, user_data):
        """ This service is responsible for creating a new department. It checks if the department already exists and raises an exception if it does. Otherwise, it calls the repository method to add the department to the database. """

        if await self.repo.check_department_exixtance(department.department_name) :
            raise DepartmentAlreadyExists("Department alreayd Exists")
        
        return await self.repo.add_department_repo(department, user_data)
    
    @log_function
    async def get_all_users_service(self, user_data):
        """ This service is responsible for fetching all users. It calls the repository method to retrieve the users from the database. """
        return await self.repo.get_all_users()

    @log_function
    async def get_all_departments(self, user_data):
        """ This service is responsible for fetching all departments. It calls the repository method to retrieve the departments from the database. """
        return await self.repo.get_all_departments_repo()
    
    @log_function
    async def add_admin_to_department_service(self, department_id : str, user_id : str, curr_user : dict):
        """ This service is responsible for adding an admin to a department. It checks if the department and user exist, and if the user is already an admin in the department. If any of these conditions are not met, it raises an appropriate exception. Otherwise, it calls the repository method to add the admin to the department. """

        data = await self.repo.check_user_department_existance(department_id, user_id)
        
        if not data['department']:
            raise DepartmentDoesNotExists("Invalid Department ID")
        
        if not data['user']:
            raise UserDoesNotExists("User does not exists")
        
        if data['user_department']:
            raise UserAlreadyExists("This user is already Admin in this department")
        
        return await self.repo.add_admin_to_department_repo(department_id, user_id, curr_user)
    
    @log_function
    async def delete_department_service(self, department_id : str, curr_user : dict):
        """This service is responsible for deleting a department. It checks if the department exists and raises an exception if it does not. Otherwise, it calls the repository method to delete the department from the database. """
        data = await self.repo.check_user_department_existance(department_id, curr_user['user_id'])

        if not data['department']:
            raise DepartmentDoesNotExists("Invalid Department ID")

        return await self.repo.delete_department_repo(department_id, curr_user)
    
    @log_function
    async def update_role_to_user_service(self, department_id : str, user_id : str, curr_user: dict):
        return await self.repo.change_role_to_user_repo(department_id, user_id, curr_user)