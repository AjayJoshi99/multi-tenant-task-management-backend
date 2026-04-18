from datetime import datetime
from fastapi import Response

from app.core.security import get_hashed_password
from app.core.security import create_access_token, create_refresh_token, decode_verification_token
from app.utils.function_logging import log_function


class AuthRepository:
    def __init__(self, db_session):
        self.db = db_session

    @log_function
    async def check_user_exixtance(self, user_email : str) -> bool:
        """ This function checks if a user with the given email already exists in the database. It returns True if the user exists, and False otherwise. """
        collection = self.db['users']
        
        user = await collection.find_one({'email' : user_email})

        if user :
            return True 
        return False
    
    
    @log_function
    async def get_hash_pass_repo(self, user_email : str) -> str:
        """This function retrieves the hashed password for a user with the given email from the database. It returns the hashed password as a string."""
        collection = self.db['users']
        user = await collection.find_one({'email' : user_email})
        return user['hashed_pass']

    @log_function
    async def register_user_repository(self, new_user : dict) -> dict:
        """This function registers a new user in the database. It takes a new_user object as input, which contains the user's name, email, and password. The function hashes the user's password and stores the user's information in the database. It returns a message indicating that the user has been registered successfully."""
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
    
    @log_function
    async def verify_email_repository(self, token : str) -> dict:
        """This function verifies the email of a user by decoding the provided token. It updates the user's email_verified field to True in the database if the token is valid. The function returns a message indicating whether the email verification was successful or if the token is invalid."""
        collection = self.db['users']

        data = decode_verification_token(token)
        email = data["sub"]

        await collection.update_one(
            {"email" : email},
            {"$set" : {"verified" : True}}
        )

        return {"message" : "Email verified successfully"}
    
    @log_function
    async def login_repo(self, response : Response, user_data) -> dict:
        """This function handles the login process for a user. It takes a Response object and user_data as input. The function retrieves the user's information from the database based on the provided email, creates an access token and a refresh token, and sets the refresh token as an HTTP-only cookie in the response. Finally, it returns a dictionary containing the access token, refresh token, and token type."""

        collection = self.db["users"]

        user = await collection.find_one(
            {
                "email" : user_data.username
            }
        )
        
        access_token = create_access_token({"username":user_data.username, "user_id": str(user["_id"]), "email" : user["email"], "is_manager" :user["is_manager"], "verified" : user["verified"]})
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
