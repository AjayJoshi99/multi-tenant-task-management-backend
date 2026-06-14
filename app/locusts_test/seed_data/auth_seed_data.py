import asyncio
from pymongo import AsyncMongoClient
from app.core.security import get_hashed_password
from app.core.config import settings

MONGO_URL = settings.MONGODB_DEVELOPMENT_URL
DB_NAME = settings.DATABASE_NAME  

client = AsyncMongoClient(MONGO_URL)
db = client[DB_NAME]

async def seed_users(n=50):
    users_collection = db["users"]
    
    await users_collection.delete_many({"email": {"$regex": "^test[0-9]+@example\\.com$"}})

    users = []
    for i in range(n):
        users.append({
            "name": f"test_user_{i}",
            "email": f"test{i}@example.com",
            "is_manager": False,
            "hashed_pass": get_hashed_password("password123"),
            "verified": True,
            "is_active": True
        })

    await users_collection.insert_many(users)
    print(f"✓ Seeded {n} users to database: {DB_NAME}")
    client.close()

if __name__ == "__main__":
    asyncio.run(seed_users())