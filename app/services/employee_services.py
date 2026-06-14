from app.repositories.employee_repository import EmployeeRepository
from app.exceptions.custome_exception_classes import NotAuthorized, DepartmentDoesNotExists
from app.utils.send_mail_celery import send_notification_mail
from app.utils.redis_caching_functions import TaskCaching
from app.utils.function_logging import log_function


class EmployeeServices:
    def __init__(self, db_session):
        self.db = db_session
        self.repo = EmployeeRepository(self.db)
        self.caching = TaskCaching()

    @log_function
    async def get_all_department_of_user_service(self, curr_user : dict):
        """This service is used to get all the department of which user is part of """
        return await self.repo.get_all_department_of_user_repo(curr_user)
    
    @log_function
    async def create_new_task_service(self, task_detail : dict, department_id : str, curr_user : dict):
        """ This service is used to create new task in given department, only user who are part of department can create task in it, and if user is manager then he can create task in any department of his organization"""

        data = await self.repo.check_department_existance(department_id)

        if not data :
            raise DepartmentDoesNotExists("Department with given Id does not exists")

        data = await self.repo.check_user_department_repo(department_id, curr_user['user_id'])

        if not data and not curr_user['is_manager'] : 
            raise NotAuthorized("User is not part of given department")
        
        result = await self.repo.create_new_task_repo(task_detail, department_id, curr_user)

        emails = await self.repo.get_email_from_user_id(result['Assigned_ids'])

        data = {
            "title" : task_detail.title,
            "description": task_detail.description,
            "priority" : task_detail.priority
        }

        self.caching.add_task(department_id, result['task_id'], result['task'])

        self.caching.add_task_to_personal_list(result['task_id'], task_detail.assign_ids)
        
        send_notification_mail.delay(emails, data)

        return result
    

    @log_function
    async def get_assigned_tasks_service(self, curr_user : dict):
        """ This service is used to get all the task assigned to user, both from department and personal assigned task, if user is manager then he can get all the task of his organization"""

        cache = self.caching.get_task_list_personal(curr_user['user_id'])

        if cache :
            return cache 
        
        result = await self.repo.get_all_assigned_task(curr_user)

        self.caching.add_tasks_user(result['task_ids'], result['data'], curr_user['user_id'])
        
        return result["data"]
    

    @log_function
    async def get_task_by_id_service(self, task_id : str, department_id : str, curr_user : dict):
        """ This service is used to get task details by task id, only user who are part of department can get task details, and if user is manager then he can get task details of any department of his organization"""

        data = await self.repo.check_department_existance(department_id)

        if not data :
            raise DepartmentDoesNotExists("Department with given Id does not exists")
        
        data = await self.repo.check_user_department_repo(department_id, curr_user['user_id'])

        if not data and not curr_user['is_manager']: 
            raise NotAuthorized("User is not part of given department")
        
        cache = self.caching.get_task(task_id)

        if cache :
            return cache

        result = await self.repo.get_task_by_id_repo(department_id, task_id)

        self.caching.add_task(department_id, task_id, data)

        return result
    

    @log_function
    async def update_task_by_id(self, department_id : str, task_details : dict, curr_user : dict):
        """ This service is used to update task details by task id, only user who are part of department can update task details, and if user is manager then he can update task details of any department of his organization"""

        data = await self.repo.check_department_existance(department_id)

        if not data :
            raise DepartmentDoesNotExists("Department with given Id does not exists")
        
        data1 = await self.repo.check_user_department_repo(department_id, curr_user['user_id'])
        data2 =  await self.repo.check_task_ownership(curr_user['user_id'], task_details.task_id)

        if not curr_user['is_manager'] and (not data1 or data1['role'] != 'admin') and not data2:
            raise NotAuthorized("User is not part of given department or not owner of task")
        
        result = await self.repo.update_task_by_id_repo(department_id, task_details.task_id, task_details, curr_user['user_id']) 
        self.caching.delete_task(department_id, task_details.task_id)
        self.caching.add_task(department_id,  task_details.task_id, result)
        
        return result

    @log_function
    async def assign_task_service(self, department_id : str, task_id : str, user_id : str, curr_user : dict):
        """ This service is used to assign task to user, only user who are part of department can assign task, and if user is manager then he can assign task of any department of his organization"""

        data = await self.repo.check_department_existance(department_id)

        if not data :
            raise DepartmentDoesNotExists("Department with given Id does not exists")

        data1 =  await self.repo.check_task_ownership(curr_user['user_id'], task_id)
        data2 = await self.repo.check_user_department_repo(department_id, curr_user['user_id'])
        data3 = await self.repo.check_user_department_repo(department_id, user_id)
        data4 = await self.repo.get_task_by_id_repo(department_id, task_id)

        if not data1 and not curr_user['is_manager'] and (not data2 or data2['role'] != 'admin'):
            raise NotAuthorized("Current user is not part of given department")
        
        if not data3 :
            raise NotAuthorized("Given user is not part of given department")
        
        emails = await self.repo.get_email_from_user_id([user_id])

        task_data = {
            "title" : data4['title'],
            "description": data4['description'],
            "priority" : data4['priority']
        }

        result = await self.repo.assign_task_to_user_repo(task_id, user_id)

        send_notification_mail.delay(emails, task_data)

        self.caching.add_task_to_personal_list(task_id, [user_id])

        return result
    
    
    @log_function
    async def delete_task_service(self, task_id : str, department_id : str, curr_user : dict):
        """ This service is used to delete task by task id, only user who are part of department can delete task, and if user is manager then he can delete task of any department of his organization"""
        data = await self.repo.check_user_department_repo(department_id, curr_user['user_id'])

        if not curr_user['is_manager'] and (not data or data['role'] != 'admin'):
            raise NotAuthorized("CurrLogged in user is not part of given department")
        
        self.caching.delete_task(department_id, task_id)

        return await self.repo.delete_task_repo(task_id, curr_user)
    
    
    @log_function
    async def get_department_tasks_service(self, department_id : str, curr_user : dict):
        """ This service is used to get all the task of given department, only user who are part of department can get task details, and if user is manager then he can get task details of any department of his organization"""
        data = await self.repo.check_user_department_repo(department_id, curr_user['user_id'])
        print(data)
        print(curr_user)
        if (not curr_user['is_manager']) and not data :
            raise NotAuthorized("CurrLogged in user is not part of given department")
        
        cache = self.caching.get_task_list_personal(department_id)
        
        if cache:
            if isinstance(cache, list) and all("title" in t for t in cache):
                return cache
        
        result = await self.repo.get_department_tasks_repo(department_id)

        self.caching.add_tasks_user(result['task_ids'], result['data'], curr_user['user_id'])
        
        return result['data'] 