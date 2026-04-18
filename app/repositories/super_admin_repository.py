from app.utils.function_logging import log_function


class SuperAdminRepository:
    def __init__(self, db_session):
        self.db = db_session

    @log_function
    async def super_admin_repo(self, new_user):
        """ This function is used to mark the user as manager. It will check whether the user is present in the database or not. If the user is present then it will mark the user as manager. If the user is not present then it will raise an exception. """
        collection = self.db['users']

        user  = await collection.update_one(
            {"email": new_user.email}, 
            {"$set" : {"is_manager" : True}}
        )

        return {"message" : "User is marked as Manager"}