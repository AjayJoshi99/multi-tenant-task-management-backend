from app.repositories.employee_repository import EmployeeRepository
from app.exceptions.custome_exception_classes import NotAuthorized


class EmployeeServices:
    def __init__(self, db_session):
        self.db = db_session
        self.repo = EmployeeRepository(self.db)

    async def get_all_department_of_user_service(self, curr_user):
        return await self.repo.get_all_department_of_user_repo(curr_user)
    
    async def create_new_task_service(self, task_detail, department_id, curr_user):

        data = await self.repo.check_user_department_repo(department_id, curr_user['user_id'])

        if not data : 
            raise NotAuthorized("User is not part of given department")
        
        return await self.repo.create_new_task_repo(task_detail, department_id, curr_user)
    
    async def get_assigned_tasks_service(self, curr_user):
        return await self.repo.get_all_assigned_task(curr_user)
    
    async def get_task_by_id_service(self, task_id, department_id, curr_user):
        data = await self.repo.check_user_department_repo(department_id, curr_user['user_id'])

        if not data : 
            raise NotAuthorized("User is not part of given department")

        return await self.repo.get_task_by_id_repo(department_id, task_id)