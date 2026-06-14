import asyncio
from pymongo import AsyncMongoClient
from app.core.config import settings
from app.core.security import get_hashed_password
from bson import ObjectId
from datetime import datetime

client = AsyncMongoClient(settings.MONGODB_DEVELOPMENT_URL)
db = client[settings.DATABASE_NAME]


async def seed():
    # 🔥 CLEAN DB FIRST (IMPORTANT)
    await db.users.delete_many({})
    await db.departments.delete_many({})
    await db.user_department.delete_many({})
    await db.tasks.delete_many({})

    # -------------------------
    # 👨‍💼 MANAGER
    # -------------------------
    manager_id = ObjectId()

    manager = {
        "_id": manager_id,
        "name": "Manager",
        "email": "manager@test.com",
        "hashed_pass": get_hashed_password("password123"),
        "is_active": True,
        "verified": True,
        "is_manager": True
    }

    # -------------------------
    # 👨‍🔧 EMPLOYEES
    # -------------------------
    employees = []

    for i in range(1, 6):
        employees.append({
            "_id": ObjectId(),
            "name": f"user{i}",
            "email": f"user{i}@test.com",
            "hashed_pass": get_hashed_password("password123"),
            "is_active": True,
            "verified": True,
            "is_manager": False
        })

    await db.users.insert_one(manager)
    await db.users.insert_many(employees)

    # -------------------------
    # 🏢 DEPARTMENT
    # -------------------------
    dept_id = ObjectId()

    department = {
        "_id": dept_id,
        "department_name": "Engineering",
        "description": "Load Test Department",
        "created_at": datetime.now(),
        "updated_at": datetime.now(),
        "is_active": True,
        "created_by": manager_id,
        "deleted_by": None
    }

    await db.departments.insert_one(department)

    # -------------------------
    # 🔗 USER-DEPARTMENT RELATION
    # -------------------------
    relations = []

    # manager = admin
    relations.append({
        "department_id": dept_id,
        "user_id": manager_id,
        "role": "admin",
        "is_active": True,
        "created_at": datetime.now(),
        "created_by": manager_id,
        "updated_at": datetime.now()
    })

    # employees = users
    for emp in employees:
        relations.append({
            "department_id": dept_id,
            "user_id": emp["_id"],
            "role": "user",
            "is_active": True,
            "created_at": datetime.now(),
            "created_by": manager_id,
            "updated_at": datetime.now()
        })

    await db.user_department.insert_many(relations)

    # -------------------------
    # 📌 PRINT IMPORTANT IDS
    # -------------------------
    print("\n✅ SEED SUCCESSFUL\n")

    print("Manager Login:")
    print("  email: manager@test.com")
    print("  password: password123\n")

    print("Employee Login:")
    for emp in employees:
        print(f"  {emp['email']} / password123")

    print("\nDepartment ID:")
    print(str(dept_id))


asyncio.run(seed())