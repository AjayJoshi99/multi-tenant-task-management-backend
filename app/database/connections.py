from pymongo import AsyncMongoClient

from app.core.config import settings

client = AsyncMongoClient(settings.MONGODB_DEVELOPMENT_URL)

database = client[settings.DATABASE_NAME]

def get_db():
    print("Connection established")
    return database