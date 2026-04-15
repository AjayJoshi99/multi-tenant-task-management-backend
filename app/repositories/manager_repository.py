from datetime import datetime
from bson import ObjectId

class ManagerRepository:
    def __init__(self, db_session):
        self.db = db_session

    async def check_department_exixtance(self, department_name):
        collection = self.db['departments']
        
        department = await collection.find_one({
            "department_name" : department_name,
            "is_active" : True
        })

        if department : return True

        return False
    
    async def check_user_department_existance(self, department_id, user_id):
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

    async def add_department_repo(self, department, user_data):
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

    async def get_all_departments_repo(self):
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
                "created_by" : department['created_by']
            })

        return l
    
    async def get_all_users(self):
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
       
        return users_data
    
    async def add_admin_to_department_repo(self, department_id, user_id, curr_user):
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
    
    async def delete_department_repo(self, department_id, curr_user):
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
    
    async def change_admin_role_repo(self, department_id, user_id, curr_user):
        collection = self.db['user_department']

        data = await collection.update_one(
            {'user_id' : ObjectId(user_id), "department_id" : ObjectId(department_id)},
            {
                "$set" : {
                    "role" : "user"
                }
            }
        )

        return {"message" : "Role of Admin is changed to User"}