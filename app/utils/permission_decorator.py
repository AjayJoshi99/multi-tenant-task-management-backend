from bson import ObjectId

from app.exceptions.custome_exception_classes import NotAuthorized, UserDoesNotExists
from app.database.connections import get_db


def check_permission(func):
    async def wrapper(*args, **kwargs):
        print(*args)
        user_id = args[2]["user_id"]
        is_manager = args[2]["is_manager"]

        if not is_manager :
            
            department_id = args[1]
            db = get_db()
            collection = db["user_department"]
            
            role = await collection.find_one(
                {"user_id": ObjectId(user_id), "department_id": ObjectId(department_id)},
                {"role": 1},
            )

            if not role :
                raise UserDoesNotExists("User does not exists in this department.")

            if not role['role'] == 'admin':
                raise NotAuthorized("Only Admin and Manager can access this routes")

            print(role['role'])
        result = await func(*args, **kwargs)
        return result

    return wrapper
