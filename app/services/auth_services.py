from app.repositories.auth_repository import AuthRepository
from app.exceptions.custome_exception_classes import UserDoesNotExists, UserAlreadyExists, IncorrectPassword
from app.core.security import verify_password
from app.utils.function_logging import log_function
from app.utils.send_mail_celery import send_mail

class AuthServices:
    def __init__(self, db_session):
        self.db = db_session
        self.repository = AuthRepository(self.db)

    @log_function
    async def register_user_service(self, new_user : dict):
        # This methods checks if user with given email already exists or not, if exists then it raises an exception otherwise it creates a new user in database and returns the result

        if await self.repository.check_user_exixtance(new_user.email):
            raise UserAlreadyExists(message="User already exixts")

        send_mail.delay(new_user.email)
        return await self.repository.register_user_repository(new_user)
    
    @log_function
    async def verify_email_service(self, token : str):
        # This method verifies the email of user by decoding the token and then it updates the email_verified field of user to True

        return await self.repository.verify_email_repository(token)
    
    @log_function
    async def login_user_service(self, response, user_data : dict) :
        # This method checks if user with given email exists or not, if not exists then it raises an exception otherwise it checks for password correctness and if password is correct then it generates a JWT token and returns the result

        if not await self.repository.check_user_exixtance(user_data.username):
            raise UserDoesNotExists(message="User does not exists")
    
        hashed_pass_db = await self.repository.get_hash_pass_repo(user_data.username)

        if not verify_password(user_data.password, hashed_pass_db):
            raise IncorrectPassword(message="Password is incorrect")
        
        return await self.repository.login_repo(response, user_data)