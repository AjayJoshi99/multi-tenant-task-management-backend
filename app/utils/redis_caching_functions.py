from datetime import datetime
from bson import ObjectId
import json

from app.core.redis_setup import redis_server

class TaskCaching:
    instance = None

    def __new__(cls):
        if cls.instance is None:
            cls.instance = super().__new__(cls)
        return cls.instance
    
    @classmethod
    def add_task(cls, department_id, task_id, task_detail):
        key = f"task_list:{department_id}"
        redis_server.lpush(key, task_id)

        task_detail = cls.prepare_for_redis(task_detail)
        task_key = f"task_key:{task_id}"
        redis_server.hset(task_key, mapping=task_detail)
        
    @classmethod
    def delete_task(cls, department_id, task_id):
        list_key = f"task_list:{department_id}"
        redis_server.lrem(list_key, 0, task_id)

        task_key = f"task_key:{task_id}" 
        redis_server.delete(task_key)

    @classmethod
    def get_task(cls, task_id):
        task_key = f"task_key{task_id}"

        return redis_server.hgetall(task_key)
    
    @classmethod
    def get_task_ids(cls, department_id):
        key = f"task_list{department_id}"

        return redis_server.lrange(key, 0, -1)
    
    @classmethod
    def get_task_list(cls, department_id):
        data = list()

        ids = cls.get_task_ids(department_id)

        for id in ids:
            task = cls.get_task(id)
            data.append(task)
        
        return data
    
    @classmethod
    def add_task_to_personal_list(cls, task_id, user_ids):
        for id in user_ids:
            str_id = str(id)
            key = f"task_list:{str_id}"
            redis_server.lpush(key, task_id)

    @classmethod
    def get_task_personal_list(cls, user_id ):
        key = f"task_list:{user_id}"
        return redis_server.lrange(key, 0, -1)
    
    @classmethod
    def set_task(cls, task_id, data):
        task_detail = cls.prepare_for_redis(data)
        task_key = f"task_key:{task_id}"
        redis_server.hset(task_key, mapping=task_detail)
    
    @classmethod
    def get_task_list_personal(cls, user_id):
        data = list()

        task_ids = cls.get_task_personal_list(user_id)

        for id in task_ids:
            task = cls.get_task(id)
            data.append(task)

        return data
    
    @classmethod
    def add_tasks_user(cls, task_ids : list, tasks : list, user_id):

        for i in range(len(tasks)): 
            current_task_id = task_ids[i]
            current_task_data = tasks[i]

            cls.add_task_to_personal_list(current_task_id, user_id)
            
            task_key = f"task_key{current_task_id}"
            task_prepared = cls.prepare_for_redis(current_task_data)
            redis_server.hset(task_key, mapping=task_prepared)
    
    @staticmethod
    def prepare_for_redis(data: dict):
        task = {}
        for key, value in data.items():
            if isinstance(value, datetime):
                task[key] = value.isoformat()
            
            elif isinstance(value, ObjectId):
                task[key] = str(value)
            
            elif isinstance(value, list):
                clean_list = [str(i) if isinstance(i, ObjectId) else i for i in value]
                task[key] = json.dumps(clean_list)
            
            elif isinstance(value, dict):
                task[key] = json.dumps({k: (str(v) if isinstance(v, ObjectId) else v) for k, v in value.items()})
                
            else:
                task[key] = value
        task['is_active'] = str(True)
                
        return task