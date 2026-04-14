from app.core.config import settings
from app.exceptions.custome_exception_classes import InvalidSuperAdminCredentials
from app.repositories.super_admin_repository import SuperAdminRepository

class SuperAdminServices:
    def __init__(self, db_session):
        self.db = db_session 
        self.repo = SuperAdminRepository(self.db)

    async def super_admin_service(self, super_email : str, super_pass, new_user: str):
        if not settings.SUPER_ADMIN_EMAIL == super_email or not settings.SUPER_ADMIN_PASSWORD == super_pass :
            raise InvalidSuperAdminCredentials(message="Invalid Super admin credentials")

        return await self.repo.super_admin_repo(new_user)