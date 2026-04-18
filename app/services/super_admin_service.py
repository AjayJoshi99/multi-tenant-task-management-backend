from app.core.config import settings
from app.exceptions.custome_exception_classes import InvalidSuperAdminCredentials
from app.repositories.super_admin_repository import SuperAdminRepository
from app.utils.function_logging import log_function

class SuperAdminServices:
    def __init__(self, db_session):
        self.db = db_session 
        self.repo = SuperAdminRepository(self.db)

    @log_function
    async def super_admin_service(self, super_email : str, super_pass, new_user: str):
        """ This service is responsible for creating a new super admin. It checks if the provided super admin credentials are valid and raises an exception if they are not. Otherwise, it calls the repository method to create the new super admin in the database. """
        if not settings.SUPER_ADMIN_EMAIL == super_email or not settings.SUPER_ADMIN_PASSWORD == super_pass :
            raise InvalidSuperAdminCredentials(message="Invalid Super admin credentials")

        return await self.repo.super_admin_repo(new_user)