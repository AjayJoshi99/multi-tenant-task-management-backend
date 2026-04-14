from pydantic import BaseModel
from typing import List


class ListOfUsers(BaseModel):
    user_ids : List[str]