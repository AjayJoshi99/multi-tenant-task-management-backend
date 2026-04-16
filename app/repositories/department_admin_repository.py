from bson import ObjectId
from datetime import datetime

from app.exceptions.custome_exception_classes import UserDoesNotExists

class DepartmentAdminRepository:
    def __init__(self, db_session):
        self.db = db_session
        
    async def check_department_existance(self, department_id):
        collection = self.db['departments']
      
        department = await collection.find_one({
            "_id" : ObjectId(department_id),
            "is_active" : True
        })
        
        if not department : return False
        return True
    
    async def check_department_user_existance(self, department_id, user_id):
        collection = self.db['user_department']

        data = await collection.find_one(
            {"user_id" : ObjectId(user_id), "department_id" : ObjectId(department_id)}
        )
    
        return data

    
    async def add_user_to_department_repo(self, department_id, user_ids, curr_user):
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
    
    async def get_all_department_users_repo(self, department_id):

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

    async def delete_user_repo(self, department_id, user_id, curr_user):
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
    
    async def change_admin_role_repo(self, department_id, user_id, curr_user):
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