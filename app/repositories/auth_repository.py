from datetime import datetime
from fastapi import Response

from app.core.security import get_hashed_password
from app.core.security import create_access_token, create_refresh_token


class AuthRepository:
    def __init__(self, db_session):
        self.db = db_session

    async def check_user_exixtance(self, user_email):
        collection = self.db['users']
        
        user = await collection.find_one({'email' : user_email})

        if user :
            return True 
        return False
    
    async def get_hash_pass_repo(self, user_email):
        collection = self.db['users']
        user = await collection.find_one({'email' : user_email})
        return user['hashed_pass']

    async def register_user_repository(self, new_user):
        collection = self.db['users']

        hashed_pass = get_hashed_password(new_user.password)
        
        user = await collection.insert_one({
            "name" : new_user.name,
            "email" : new_user.email,
            "is_manager" : False,
            "hashed_pass" : hashed_pass,
            "created_at" : datetime.now(),
            "is_active" : True,
            "verified" : False
        })
        
        return {"message" : "user registerd!!!"}
    
    async def login_repo(self, response : Response, user_data) -> dict:

        collection = self.db["users"]

        user = await collection.find_one(
            {
                "email" : user_data.username
            }
        )
        
        access_token = create_access_token({"username":user_data.username, "user_id": str(user["_id"]), "email" : user["email"], "is_manager" :user["is_manager"]})
        refresh_token = create_refresh_token({"username":user_data.username, "user_id": str(user["_id"]), "email" : user["email"]})

        response.set_cookie(
            key="refresh_token",
            value=refresh_token,
            httponly=True,
            secure=False,
            samesite="lax",
            max_age=604800,
            path="/"
        )

        return {
            "access_token" : access_token,
            "refresh_token" : refresh_token,
            "token_type": "bearer"
        }
