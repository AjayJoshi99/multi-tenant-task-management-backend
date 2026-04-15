from app.repositories.employee_repository import EmployeeRepository
from app.exceptions.custome_exception_classes import NotAuthorized, DepartmentDoesNotExists


class EmployeeServices:
    def __init__(self, db_session):
        self.db = db_session
        self.repo = EmployeeRepository(self.db)

    async def get_all_department_of_user_service(self, curr_user):
        return await self.repo.get_all_department_of_user_repo(curr_user)
    
    async def create_new_task_service(self, task_detail, department_id, curr_user):

        data = await self.repo.check_department_existance(department_id)

        if not data :
            raise DepartmentDoesNotExists("Department with given Id does not exists")

        data = await self.repo.check_user_department_repo(department_id, curr_user['user_id'])

        if not data and not curr_user['ia_manager'] : 
            raise NotAuthorized("User is not part of given department")
        
        return await self.repo.create_new_task_repo(task_detail, department_id, curr_user)
    
    async def get_assigned_tasks_service(self, curr_user):
        return await self.repo.get_all_assigned_task(curr_user)
    
    async def get_task_by_id_service(self, task_id, department_id, curr_user):

        data = await self.repo.check_department_existance(department_id)

        if not data :
            raise DepartmentDoesNotExists("Department with given Id does not exists")
        
        data = await self.repo.check_user_department_repo(department_id, curr_user['user_id'])

        if not data and not curr_user['ia_manager']: 
            raise NotAuthorized("User is not part of given department")

        return await self.repo.get_task_by_id_repo(department_id, task_id)
    
    async def update_task_by_id(self, department_id, task_details, curr_user):

        data = await self.repo.check_department_existance(department_id)

        if not data :
            raise DepartmentDoesNotExists("Department with given Id does not exists")
        
        data1 = await self.repo.check_user_department_repo(department_id, curr_user['user_id'])
        data2 =  await self.repo.check_task_ownership(curr_user['user_id'], task_details.task_id)

        if (not curr_user['is_manager'] and not data1) and (not data1['role'] == 'admin') and not data2:
            raise NotAuthorized("User is not part of given department")
        
        return await self.repo.update_task_by_id_repo(department_id, task_details.task_id, task_details, curr_user['user_id']) 

    async def assign_task_service(self, department_id, task_id, user_id, curr_user):

        data = await self.repo.check_department_existance(department_id)

        if not data :
            raise DepartmentDoesNotExists("Department with given Id does not exists")

        data1 =  await self.repo.check_task_ownership(curr_user['user_id'], task_id)
        data2 = await self.repo.check_user_department_repo(department_id, curr_user['user_id'])
        data3 = await self.repo.check_user_department_repo(department_id, user_id)

        if (not data1) and (not curr_user['is_manager']) and (not data2['role'] == 'admin'):
            raise NotAuthorized("Currect user is not part of given department")
        
        if not data3 :
            raise NotAuthorized("Given user is not part of given department")
            
        return await self.repo.assign_task_to_user_repo(task_id, user_id)
    
    async def delete_task_service(self, task_id, department_id, curr_user):
        data = await self.repo.check_user_department_repo(department_id, curr_user['user_id'])

        if not curr_user['is_manager'] and not data  and not data['role'] == 'admin':
            raise NotAuthorized("Currect user is not part of given department")

        return await self.repo.delete_task_repo(task_id, curr_user)