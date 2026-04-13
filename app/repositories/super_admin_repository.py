
class SuperAdminRepository:
    def __init__(self, db_session):
        self.db = db_session

    async def super_admin_repo(self, new_user):
        collection = self.db['users']

        print(new_user)
        user  = await collection.update_one(
            {"email": new_user.email},
            {"$set" : {"is_manager" : True}}
        )

        return {"message" : "User is marked as Manager"}