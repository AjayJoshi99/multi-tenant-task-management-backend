from bson import ObjectId

from app.exceptions.custome_exception_classes import NotAuthorized, UserDoesNotExists
from app.database.connections import get_db


def check_permission(func):
    """This decorator is used to check if the user has the permission to access the route. It checks if the user is a manager or an admin of the department. If the user is a manager, it allows access to all routes. If the user is an admin, it allows access to all routes except the ones that are only for managers."""
    async def wrapper(*args, **kwargs):
        
        user_id = args[3]["user_id"]
        is_manager = args[3]["is_manager"]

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
