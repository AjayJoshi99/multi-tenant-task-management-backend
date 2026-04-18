from bson import ObjectId
from datetime import datetime

from app.exceptions.custome_exception_classes import UserDoesNotExists
from app.utils.function_logging import log_function

class DepartmentAdminRepository:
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
        
        if not department : return False
        return True
    
    @log_function
    async def check_department_user_existance(self, department_id : str, user_id : str):
        """ This function checks whether the user is part of the department or not."""

        collection = self.db['user_department']

        data = await collection.find_one(
            {"user_id" : ObjectId(user_id), "department_id" : ObjectId(department_id)}
        )
    
        return data

    @log_function
    async def add_user_to_department_repo(self, department_id : str, user_ids : list, curr_user : dict):
        """ This function adds the user to the department. If the user is already part of the department and is active then it will be added to the list of already exists users. If the user is already part of the department and is not active then it will be updated to active and added to the list of added users. If the user is not part of the department then it will be added to the department and added to the list of added users. If the user id is wrong then it will be added to the list of wrong id users."""

        collection = self.db['user_department']
        false_ids = list()
        true_ids = list()
        already_exixts = list()

        for user_id in user_ids.user_ids:
            user_db = self.db['users']

            user = await user_db.find_one({'_id' : ObjectId(user_id)})

            if not user :
                false_ids.append(user_id)
                continue

            user_dept = await collection.find_one({'user_id': ObjectId(user_id), "department_id": ObjectId(department_id)})

            if user_dept and user_dept['is_active'] == False :
                await collection.update_one(
                    {'user_id': ObjectId(user_id), "department_id": ObjectId(department_id)},
                    {
                        "$set" : {
                            "is_active" : True,
                            "updated_by" : ObjectId(curr_user['user_id']),
                            "updated_at" : datetime.now()
                        }
                    }
                )
                true_ids.append(user_id)
                continue

            if user_dept :
                already_exixts.append(user_id)
                continue
            
            data = {
                "department_id" : ObjectId(department_id),
                "user_id" : ObjectId(user_id),
                "role" : "user",
                "is_active" : True,
                "created_at" : datetime.now(),
                "created_by" : curr_user['user_id'],
                "updated_at" : datetime.now(),
                "updated_by" : ObjectId(curr_user['user_id'])
            }
            
            users = await collection.insert_one(data)

            true_ids.append(user_id)

        return {"message" : "User added to department",
                "added_users" : true_ids,
                "wrong_id_users" : false_ids,
                "already_exists_users" : already_exixts
                }
    
    @log_function
    async def get_all_department_users_repo(self, department_id : str):
        """ This function gets all the users of the department along with their role in the department and their active status. """

        pipeline = [
            {
                "$match": { "department_id": ObjectId(department_id) }
            },
            {
                "$lookup": {
                    "from": "users",           
                    "localField": "user_id",   
                    "foreignField": "_id",    
                    "as": "user_details"       
                }
            },
            {
                "$unwind": "$user_details"     
            },
            {
                "$project": {                  
                    "_id": 0,
                    "role": 1,
                    "user_name": "$user_details.name",
                    "user_email": "$user_details.email",
                    "is_active": "$user_details.is_active"
                }
            }
        ]
        collection = self.db['user_department']
        cursor = await collection.aggregate(pipeline)
        users = await cursor.to_list(length=None)

        l = list()

        for user in users:
            l.append({
                "user_email" : user['user_email'],
                "user_name" : user['user_name'],
                "is_active" : user['is_active'],
                "role" : user["role"]
            })

        return {"users" : l}

    @log_function
    async def delete_user_repo(self, department_id : str, user_id : str, curr_user : dict):
        """ This function deletes the user from the department. It will not delete the user from the database but it will set the is_active field to False in the user_department collection. """

        collection = self.db['user_department']

        data = await collection.update_one(
            {"department_id" : ObjectId(department_id), "user_id" : ObjectId(user_id)},
            {
                "$set" : {"is_active" : False, "updated_at" : datetime.now(), "updated_by" : ObjectId(curr_user['user_id'])}
            }  
        )

        if not data : 
            raise UserDoesNotExists("User is not part of given department")

        return {"message" : "User deleted Successfully"}
    
    @log_function
    async def change_admin_role_repo(self, department_id : str, user_id : str, curr_user : dict):
        """THis function changes the role of the user to admin. It will check whether the user is part of the department or not. If the user is not part of the department then it will raise an exception. If the user is part of the department then it will change the role to admin."""

        collection = self.db['user_department']

        await collection.update_one(
            {"department_id" : ObjectId(department_id), "user_id" : ObjectId(user_id)},
            {
                "$set" : {
                    "role" : "admin",
                    "updated_at" : datetime.now(),
                    "updated_by" : ObjectId(curr_user['user_id'])
                }
            }
        )

        return {"message" : "Role is updated successfully!"}