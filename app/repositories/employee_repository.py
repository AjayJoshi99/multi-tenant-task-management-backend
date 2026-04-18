from bson import ObjectId
from datetime import datetime
from pymongo import ReturnDocument

from app.exceptions.custome_exception_classes import TaskDoesNotExists
from app.utils.function_logging import log_function


class EmployeeRepository:
    def __init__(self, db_session):
        self.db = db_session

    @log_function
    async def check_department_existance(self, department_id : str):
        """ This function checks whether the department exists or not and also checks if it is active or not. """
        collection = self.db['departments']

        department = await collection.find_one({
            "_id" : ObjectId(department_id),
            "is_active" : True
        })

        return department
    
    @log_function
    async def get_email_from_user_id(self, user_ids: list):
        """ This function gets the email of the user from the user id. It will return a list of email ids corresponding to the list of user ids. If the user id is wrong then it will return None for that user id. """
        collection = self.db['users']

        email_list = list()

        for user_id in user_ids:
            user = await collection.find_one({"_id" : ObjectId(user_id)})
            email_list.append(user['email'])

        return email_list

    @log_function
    async def get_all_department_of_user_repo(self, curr_user : dict):
        """ This function gets all the departments of the user. It will return a list of departments along with their details in which the user is present and is active. """
        collection = self.db["user_department"]

        cursor = await collection.aggregate(
            [
                {"$match": {"user_id": ObjectId(curr_user["user_id"])}},
                {
                    "$lookup": {
                        "from": "departments",
                        "localField": "department_id",
                        "foreignField": "_id",
                        "as": "department_details",
                    }
                },
                {"$unwind": "$department_details"},
                {
                    "$project": {
                        "department_id": "$department_details._id",
                        "department_name": "$department_details.department_name",
                        "description": "$department_details.description",
                        "created_at": "$department_details.created_at",
                        "is_active": "$department_details.is_active",
                    }
                },
                {
                    "$match": {"is_active": True}
                }
            ]
        )

        departments = await cursor.to_list(length=None)

        l = list()

        for department in departments:
            l.append(
                {
                    "department_id": str(department["department_id"]),
                    "department_name": department["department_name"],
                    "description": department["description"],
                    "created_at": department["created_at"],
                    "is_active": department["is_active"],
                }
            )

        return {"departments" : l}

    @log_function
    async def check_user_department_repo(self, department_id : str, user_id : str):
        """ This function checks whether the user is part of the department or not and also checks if the user is active in the department or not. """
        collection = self.db["user_department"]

        data = await collection.find_one(
            {"department_id": ObjectId(department_id), "user_id": ObjectId(user_id), "is_active" : True}
        )

        return data

    @log_function
    async def create_new_task_repo(self, task_detail : dict, department_id : str, curr_user : dict):
        """ This function creates a new task in the department. It will check whether the assigned users are part of the department or not. If the assigned user is not part of the department then it will not be assigned to the task and it will be added to the list of invalid user ids. If the assigned user is part of the department then it will be assigned to the task and it will be added to the list of valid user ids. It will return the details of the created task along with the list of valid user ids and invalid user ids. """
        collection = self.db["tasks"]

        true_ids = list()
        false_ids = list()

        true_ids.append(curr_user["user_id"])
        user_department = self.db["user_department"]

        for user_id in task_detail.assign_ids:
            if not user_id : continue
            user = await user_department.find_one({"user_id": ObjectId(user_id), "department_id" : ObjectId(department_id)})
            if not user:
                false_ids.append(user_id)
                continue

            true_ids.append(user_id)

        data = {
            "title": task_detail.title,
            "description": task_detail.description,
            "department_id": ObjectId(department_id),
            "status": "pending",
            "assigned_ids": [ObjectId(i) for i in true_ids],
            "custome_fields": task_detail.custom_field,
            "due_date": task_detail.due_date,
            "priority": task_detail.priority,
            "created_by": ObjectId(curr_user["user_id"]),
            "created_at": datetime.now(),
            "Updated_at": datetime.now(),
            "updated_by": ObjectId(
                curr_user["user_id"],
            ),
            "is_active" : True
        }

        task = await collection.insert_one(data)
        data['created_by'] = str(data['created_by'])
        data['updated_by'] = str(data['updated_by'])
        data['department_id'] = str(data['department_id'])
        data['assigned_ids'] = [str(i) for i in data['assigned_ids']]
        data.pop('_id')

        return {
            "message": f"Task is created",
            "task_id" : str(task.inserted_id),
            "task" : data,
            "Assigned_ids": true_ids,
            "Invalid_ids": false_ids,
        }

    @log_function
    async def get_all_assigned_task(self, curr_user : dict):
        """ This function gets all the tasks which are assigned to the user. It will return a list of tasks along with their details in which the user is assigned and is active. """
        collection = self.db["tasks"]
        
        cursor = collection.find({"assigned_ids": ObjectId(curr_user["user_id"])})

        tasks = await cursor.to_list(length=None)

        l = list()
        task_ids = list()

        for task in tasks:
            task_ids.append(task['_id'])
            l.append(
                {
                    "title": task["title"],
                    "description": task["description"],
                    "department_id": str(task["department_id"]),
                    "status": task["status"],
                    "custome_fields": task["custome_fields"],
                    "due_date": task["due_date"],
                    "priority": task["priority"],
                    "created_by": str(task["created_by"]),
                    "created_at": task["created_at"],
                    "Updated_at": task["Updated_at"],
                    "updated_by": str(task["updated_by"]),
                     "is_active" : True
                }
            )

        task_ids = [str(i) for i in task_ids]

        return {"data" : l, "task_ids" : task_ids}

    @log_function
    async def get_task_by_id_repo(self, department_id : str, task_id : str):
        """ This function gets the task by id. It will check whether the task is present in the department or not and also checks if the task is active or not. If the task is present and active then it will return the details of the task. If the task is not present or not active then it will raise an exception. """
        collection = self.db["tasks"]

        task = await collection.find_one(
            {"department_id": ObjectId(department_id), "_id": ObjectId(task_id), "is_active" : True}
        )

        if not task:
            raise TaskDoesNotExists("Task is not present")

        data = {
            "title": task["title"],
            "description": task["description"],
            "department_id": str(task["department_id"]),
            "status": task["status"],
            "custome_fields": task["custome_fields"],
            "due_date": task["due_date"],
            "priority": task["priority"],
            "created_by": str(task["created_by"]),
            "created_at": task["created_at"],
            "Updated_at": task["Updated_at"],
            "updated_by": str(task["updated_by"]),
            "is_active" : True
        }

        return data

    @log_function
    async def check_task_ownership(self, user_id : str, task_id : str):
        """ This function checks whether the user is the creator of the task or not. It will return True if the user is the creator of the task and False if the user is not the creator of the task. """
        collection = self.db["tasks"]
        task = await collection.find_one(
            {"_id": ObjectId(task_id), "created_by": ObjectId(user_id), "is_active": True}
        )
        return task

    @log_function
    async def update_task_by_id_repo(
        self, department_id : str, task_id : str, task_detail : dict, user_id : str
    ):
        """ This function updates the task by id. It will check whether the task is present in the department or not and also checks if the task is active or not. If the task is present and active then it will update the details of the task. If the task is not present or not active then it will raise an exception. """
        collection = self.db["tasks"]

        task = await collection.find_one_and_update(
            {"department_id": ObjectId(department_id), "_id": ObjectId(task_id)},
            {
                "$set": {
                    "title": task_detail.title,
                    "description": task_detail.description,
                    "status": task_detail.status,
                    "custome_fields": task_detail.custome_fields,
                    "due_date": task_detail.due_date,
                    "priority": task_detail.priority,
                    "Updated_at": datetime.now(),
                    "updated_by": ObjectId(user_id),
                }
            },
            return_document=ReturnDocument.AFTER  
        )

        return {
            "title": task["title"],
            "description": task["description"],
            "department_id": str(task["department_id"]),
            "status": task["status"],
            "custome_fields": task.get("custome_fields", []), 
            "due_date": task["due_date"],
            "priority": task["priority"],
            "created_by": str(task["created_by"]),
            "created_at": task["created_at"],
            "Updated_at": task["Updated_at"],
            "updated_by": str(task["updated_by"]),
            "is_active": task.get("is_active", True)
        }
    
    
    async def assign_task_to_user_repo(self, task_id : str, user_id : str):
        """ This function assigns the task to the user. It will check whether the task is present and active or not. If the task is present and active then it will assign the task to the user. If the task is not present or not active then it will raise an exception. """
        collection = self.db['tasks']

        task = await collection.update_one(
            {"_id" : ObjectId(task_id)},
            {
               "$push": {"assigned_ids": ObjectId(user_id) }
            }
        )

        return {"message" : "Task Updated Successfully"}
    
    async def delete_task_repo(self, task_id : str, curr_user : dict):
        """ This function deletes the task. It will check whether the task is present and active or not. If the task is present and active then it will delete the task. If the task is not present or not active then it will raise an exception. It will not delete the task from the database but it will set the is_active field to False in the tasks collection. """
        collection = self.db['tasks']

        data = await collection.update_one(
            {"_id": ObjectId(task_id)},
            {
                "$set" : {
                    "is_active" : False,
                    "updated_by" : ObjectId(curr_user['user_id']),
                    "updated_at" : datetime.now()
                }
            }
        )

        return {"message" : "Task is Deleted Successfully"}
    
    async def get_department_tasks_repo(self, department_id : str):
        """ This function gets all the tasks of the department. It will return a list of tasks along with their details in which the department id is same as the given department id and is active. """
        collection = self.db['tasks']

        cursor = collection.find({"department_id": ObjectId(department_id), "is_active" : True})

        result = await cursor.to_list(length=None)
        
        data = []
        task_ids = []
        for task in result:
            task_ids.append(task['_id'])
            data.append({
                "title": task["title"],
                "description": task["description"],
                "department_id": str(task["department_id"]),
                "status": task["status"],
                "custome_fields": task["custome_fields"],
                "due_date": task["due_date"],
                "priority": task["priority"],
                "created_by": str(task["created_by"]),
                "created_at": task["created_at"],
                "Updated_at": task["Updated_at"],
                "updated_by": str(task["updated_by"]),
                "is_active" : True
            })

        task_ids= [str(i) for i in task_ids]
        
        return {"data" : data, "task_ids" : task_ids}