from datetime import datetime
from bson import ObjectId

class ManagerRepository:
    def __init__(self, db_session):
        self.db = db_session

    async def check_department_exixtance(self, department_name):
        collection = self.db['departments']
        
        department = await collection.find_one({
            "department_name" : department_name
        })

        if department : return True

        return False
    
    async def check_user_department_existance(self, department_id, user_id):
        collection = self.db['departments']

        data = dict()
        department = await collection.find_one({
            "_id" : ObjectId(department_id)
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
        print(user_data)
        data = {
            "department_name" : department.department_name,
            "description" :  department.description,
            "created_at" : datetime.now(),
            "is_active" : True,
            "created_by" : user_data["user_id"] ,
            "updated_at" : datetime.now()
        }

        await collection.insert_one(
            data
        )

        return {"message" : "Department is created successfully"}

    async def get_all_departments_repo(self):
        collection = self.db['departments']

        cursor =  collection.find({})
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
        print(users)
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