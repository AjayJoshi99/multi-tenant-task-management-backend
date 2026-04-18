from datetime import datetime
from bson import ObjectId

from app.utils.function_logging import log_function


class ManagerRepository:
    def __init__(self, db_session):
        self.db = db_session

    @log_function
    async def check_department_exixtance(self, department_name : str):
        """ This function checks whether the department exists or not and also checks if it is active or not. It will return True if the department exists and is active and False if the department does not exist or is not active. """
        collection = self.db['departments']
        
        department = await collection.find_one({
            "department_name" : department_name,
            "is_active" : True
        })

        if department : return True

        return False
    
    @log_function
    async def check_user_department_existance(self, department_id : str, user_id : str):
        """ This function checks whether the user is part of the department or not. It will return the data if the user is part of the department and None if the user is not part of the department. """
        collection = self.db['departments']

        data = dict()
        department = await collection.find_one({
            "_id" : ObjectId(department_id),
            "is_active" : True
        })

        data.update({'department' : department})

        collection = self.db['users']

        user = await collection.find_one({
            "_id" : ObjectId(user_id)
        })

        data.update({'user' : user})

        collection = self.db['user_department']

        user_department = await collection.find_one({
            'user_id' : ObjectId(user_id),
            'department_id' : ObjectId(department_id)
        })

        data.update({'user_department' : user_department})

        return data

    @log_function
    async def add_department_repo(self, department, user_data):
        """ This function adds the department. It will check whether the department with the same name exists or not. If the department with the same name exists and is not active then it will update the is_active field to True and update the updated_at field to current time. If the department with the same name does not exist then it will create a new department with the given details. It will return a message whether the department is created successfully or not. """
        collection = self.db['departments']
        
        department_check = await collection.find_one({
            "department_name" : department.department_name,
            "is_active" : False
        })

        if department_check :
            await collection.update_one(
                {"department_name" : department.department_name},
                {"$set": {"is_active":True, "updated_at" : datetime.now(),}}
            )
            return {"message" : "Department is created successfully"}

        data = {
            "department_name" : department.department_name,
            "description" :  department.description,
            "created_at" : datetime.now(),
            "is_active" : True,
            "created_by" : user_data["user_id"] ,
            "updated_at" : datetime.now(),
            "deleted_by" : None
        }

        await collection.insert_one(
            data
        )

        return {"message" : "Department is created successfully"}

    @log_function
    async def get_all_departments_repo(self):
        """ This function gets all the departments. It will return a list of departments along with their details in which the is_active field is True. """
        collection = self.db['departments']

        cursor =  collection.find({"is_active" : True})
        departments = await cursor.to_list()

        l = list()

        for department in departments:
            l.append({
                "department_id": str(department["_id"]),
                "department_name" : department["department_name"],
                "description" : department["description"],
                "created_at" : str(department['created_at']),
                "is_active" : department['is_active'],
                "created_by" : str(department['created_by'])
            })

        return {"departments" : l}
    
    @log_function
    async def get_all_users(self):
        """ This function gets all the users. It will return a list of users along with their details in which the is_active field is True. """
        collection = self.db['users']

        cursor = collection.find({})
        users = await cursor.to_list()
        
        users_data = list()

        for user in users:
            users_data.append({
                "user_id" : str(user['_id']),
                "name" : user['name'],
                "email" : user['email'],
                "is_active" : user["is_active"],
                "verified" : user['verified']
            })
       
        return {"users":users_data}
    
    @log_function
    async def add_admin_to_department_repo(self, department_id : str, user_id : str, curr_user : dict):
        """ This function adds the admin to the department. It will check whether the user is already part of the department or not. If the user is already part of the department and is not active then it will update the is_active field to True and update the updated_at field to current time. If the user is already part of the department and is active then it will raise an exception. If the user is not part of the department then it will add the user to the department with the role of admin. It will return a message whether the admin is added to the department successfully or not. """
        collection = self.db['user_department']

        data = {
            "department_id" : ObjectId(department_id),
            "user_id" : ObjectId(user_id),
            "role" : "admin",
            "is_active" : True,
            "created_at" : datetime.now(),
            "created_by" : curr_user['user_id'],
            "updated_at" : datetime.now()
        }

        await collection.insert_one(
            data
        )

        return {"message" : f"Admin({user_id}) added to department({department_id})"}
    
    @log_function
    async def delete_department_repo(self, department_id : str, curr_user : dict):
        """ This function deletes the department. It will check whether the department exists or not and also checks if it is active or not. If the department exists and is active then it will set the is_active field to False and update the updated_at field to current time. If the department does not exist or is not active then it will raise an exception. It will return a message whether the department is deleted successfully or not. """
        collection = self.db['departments']

        department = await collection.update_one(
            {"_id" : ObjectId(department_id)},
            {"$set" : {
                "is_active" : False,
                "deleted_by" : ObjectId(curr_user['user_id'])
            }}
        )
        print(department)
        return {"message" : "Department is deleted"}
    
    @log_function
    async def change_role_to_user_repo(self, department_id : str, user_id : str , curr_user : dict):
        collection = self.db['user_department']

        data = await collection.update_one(
            {"department_id" : ObjectId(department_id), "user_id" : ObjectId(user_id)},
            {
                "$set" : {
                    "role" : "user",
                    "updated_at" : datetime.now()
                }
            }
        )

        if not data : 
            return {"message" : "invalid user or department id"}

        return {"message" : "Role upadated to user"}