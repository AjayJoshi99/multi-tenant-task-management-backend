from datetime import datetime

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