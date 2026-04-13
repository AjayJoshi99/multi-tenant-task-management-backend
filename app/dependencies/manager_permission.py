from fastapi import Depends, HTTPException, status
from typing import Annotated

from app.dependencies.dependencies import get_current_user
from app.exceptions.custome_exception_classes import NotAuthorized

class PermissionChecker:

    def __call__(self, user: Annotated[dict , Depends(get_current_user)]):
        if not user['is_manager']:
            raise NotAuthorized(message="You do not have the required permissions")
        return user