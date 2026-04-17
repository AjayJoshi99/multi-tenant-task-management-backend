from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):
    SUPER_ADMIN_EMAIL : str 
    SUPER_ADMIN_PASSWORD : str
    MONGODB_DEVELOPMENT_URL : str 
    DATABASE_NAME : str
    ACCESS_SECRET_KEY : str
    REFRESH_SECRET_KEY : str
    ACCESS_TOKEN_EXPIRE_MINUTES : int
    REFRESH_TOKEN_EXPIRE_MINUTES : int
    ENCRYPTION_ALGO : str
    PASS_HASHING_ALGORITHM : str
    REDIS_HOST : str
    REDIS_PORT : int 
    CELERY_BROKER : str
    CELERY_BACKEND : str
    MAIL_USERNAME : str
    MAIL_PASSWORD : str
    MAIL_FROM : str
    MAIL_PORT : int
    MAIL_SERVER : str 
    MAIL_FROM_NAME : str 
    MAIL_TLS : bool = False
    MAIL_SSL : bool = True
    USE_CREDENTIALS : bool = True
    TESTING_DATABASE_NAME : str


settings = Settings()