import asyncio
from pymongo import AsyncMongoClient
from bson import ObjectId
from datetime import datetime

from app.core.security import get_hashed_password
from app.core.config import settings

client = AsyncMongoClient(settings.MONGODB_DEVELOPMENT_URL)
db = client[settings.DATABASE_NAME]


async def seed_department_admin():
    users_col = db["users"]
    dept_col = db["departments"]
    user_dept_col = db["user_department"]

    # 🔥 Clean old test data
    await users_col.delete_many({"email": {"$regex": "dept_test"}})
    await dept_col.delete_many({"department_name": {"$regex": "dept_test"}})
    await user_dept_col.delete_many({})

    # 👨‍💼 Manager
    manager = {
        "name": "Manager",
        "email": "dept_manager@test.com",
        "hashed_pass": get_hashed_password("password123"),
        "is_manager": True,
        "verified": True,
        "is_active": True
    }

    manager_res = await users_col.insert_one(manager)
    manager_id = manager_res.inserted_id

    # 👥 Users
    users = []
    for i in range(10):
        users.append({
            "name": f"user_{i}",
            "email": f"dept_test_user{i}@test.com",
            "hashed_pass": get_hashed_password("password123"),
            "is_manager": False,
            "verified": True,
            "is_active": True
        })

    user_res = await users_col.insert_many(users)
    user_ids = user_res.inserted_ids

    # 🏢 Department
    department = {
        "department_name": "dept_test_main",
        "description": "Test Department",
        "created_at": datetime.now(),
        "is_active": True,
        "created_by": manager_id,
        "updated_at": datetime.now(),
        "deleted_by": None
    }

    dept_res = await dept_col.insert_one(department)
    department_id = dept_res.inserted_id

    # 🔗 Manager as admin
    await user_dept_col.insert_one({
        "department_id": department_id,
        "user_id": manager_id,
        "role": "admin",
        "is_active": True,
        "created_at": datetime.now(),
        "created_by": manager_id,
        "updated_at": datetime.now(),
        "updated_by": manager_id
    })

    print("✅ Seed complete")
    print("Manager:", manager["email"])
    print("Department ID:", department_id)
    print("Sample User IDs:", user_ids[:3])


if __name__ == "__main__":
    asyncio.run(seed_department_admin())