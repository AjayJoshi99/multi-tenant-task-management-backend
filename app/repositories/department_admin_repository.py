from bson import ObjectId
from datetime import datetime

class DepartmentAdminRepository:
    def __init__(self, db_session):
        self.db = db_session
        
    async def check_department_existance(self, department_name):
        collection = self.db['departments']
        
        department = await collection.find_one({
            "department_name" : department_name
        })

        if department : return True

        return False
    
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
                "updated_at" : datetime.now()
            }
            
            users = await collection.insert_one(data)

            true_ids.append(user_id)

        return {f"User added to department are : {true_ids}. Users with wrong ids are : {false_ids}. Users already exists are : {already_exixts}"}
    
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
        print(users)

        l = list()

        for user in users:
            l.append({
                "user_email" : user['user_email'],
                "user_name" : user['user_name'],
                "is_active" : user['is_active'],
                "role" : user["role"]
            })

        return l
