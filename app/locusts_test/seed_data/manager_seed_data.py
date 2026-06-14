# manager_seed.py

import asyncio
from pymongo import AsyncMongoClient
from app.core.security import get_hashed_password
from app.core.config import settings

client = AsyncMongoClient(settings.MONGODB_DEVELOPMENT_URL)
db = client[settings.DATABASE_NAME]


async def seed_manager_data():
    users_col = db["users"]
    dept_col = db["departments"]

    # 🔥 Clean old test data
    await users_col.delete_many({"email": {"$regex": "test"}})
    await dept_col.delete_many({"department_name": {"$regex": "dept_"}})

    # 👨‍💼 Manager
    manager = {
        "name": "Manager",
        "email": "manager@test.com",
        "hashed_pass": get_hashed_password("password123"),
        "is_manager": True,
        "verified": True,
        "is_active": True
    }

    # 👥 Users
    users = []
    for i in range(20):
        users.append({
            "name": f"user_{i}",
            "email": f"user{i}@test.com",
            "hashed_pass": get_hashed_password("password123"),
            "is_manager": False,
            "verified": True,
            "is_active": True
        })

    await users_col.insert_one(manager)
    await users_col.insert_many(users)

    print("✅ Seeded manager + users")


if __name__ == "__main__":
    asyncio.run(seed_manager_data())