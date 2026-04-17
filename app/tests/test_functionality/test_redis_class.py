# app/tests/test_services/test_task_caching.py

import pytest
import json
from unittest.mock import MagicMock, patch, call
from datetime import datetime
from bson import ObjectId

from app.utils.redis_caching_functions import TaskCaching


@pytest.fixture(autouse=True)
def mock_redis():
    with patch("app.utils.redis_caching_functions.redis_server") as mock:
        yield mock


class TestSingleton:
    def test_singleton_returns_same_instance(self):
        a = TaskCaching()
        b = TaskCaching()
        assert a is b


class TestPrepareForRedis:
    def test_datetime_converted_to_isoformat(self):
        dt = datetime(2024, 1, 15, 10, 30, 0)
        result = TaskCaching.prepare_for_redis({"created_at": dt})
        assert result["created_at"] == dt.isoformat()

    def test_objectid_converted_to_string(self):
        oid = ObjectId()
        result = TaskCaching.prepare_for_redis({"_id": oid})
        assert result["_id"] == str(oid)

    def test_list_with_objectid_json_dumped(self):
        oid = ObjectId()
        result = TaskCaching.prepare_for_redis({"assign_ids": [oid, "plain"]})
        parsed = json.loads(result["assign_ids"])
        assert parsed == [str(oid), "plain"]

    def test_plain_list_json_dumped(self):
        result = TaskCaching.prepare_for_redis({"tags": ["a", "b"]})
        assert json.loads(result["tags"]) == ["a", "b"]

    def test_dict_value_json_dumped(self):
        oid = ObjectId()
        result = TaskCaching.prepare_for_redis({"meta": {"owner": oid}})
        parsed = json.loads(result["meta"])
        assert parsed == {"owner": str(oid)}

    def test_plain_value_kept_as_is(self):
        result = TaskCaching.prepare_for_redis({"title": "Fix bug"})
        assert result["title"] == "Fix bug"

    def test_is_active_always_added(self):
        result = TaskCaching.prepare_for_redis({"title": "task"})
        assert result["is_active"] == str(True)

    def test_empty_dict(self):
        result = TaskCaching.prepare_for_redis({})
        assert result == {"is_active": str(True)}


# class TestAddTasksUser:
#     def test_hset_called_for_each_task(self, mock_redis):
#         tasks = [{"title": "A"}, {"title": "B"}]
#         task_ids = [1, 2]
#         TaskCaching.add_tasks_user(task_ids, tasks, user_id=[99])  # ← list
#         assert mock_redis.hset.call_count == 2

#     def test_lpush_called_for_each_task(self, mock_redis):
#         tasks = [{"title": "A"}, {"title": "B"}]
#         TaskCaching.add_tasks_user([1, 2], tasks, user_id=[99])    # ← list
#         assert mock_redis.lpush.call_count == 2

#     def test_correct_task_keys_used(self, mock_redis):
#         TaskCaching.add_tasks_user([7], [{"title": "T"}], user_id=[3])  # ← list
#         args, _ = mock_redis.hset.call_args
#         assert args[0] == "task_key:7"  

class TestDeleteTask:
    def test_lrem_called(self, mock_redis):
        TaskCaching.delete_task(10, 99)
        mock_redis.lrem.assert_called_once_with("task_list:10", 0, 99)

    def test_delete_called(self, mock_redis):
        TaskCaching.delete_task(10, 99)
        mock_redis.delete.assert_called_once_with("task_key:99")


class TestGetTask:
    def test_returns_hgetall_result(self, mock_redis):
        mock_redis.hgetall.return_value = {"title": "Fix bug"}
        result = TaskCaching.get_task(5)
        mock_redis.hgetall.assert_called_once_with("task_key5")
        assert result == {"title": "Fix bug"}

    def test_returns_empty_dict_when_not_found(self, mock_redis):
        mock_redis.hgetall.return_value = {}
        assert TaskCaching.get_task(999) == {}


class TestGetTaskIds:
    def test_lrange_called_with_correct_key(self, mock_redis):
        mock_redis.lrange.return_value = [1, 2, 3]
        result = TaskCaching.get_task_ids(dept_id := 10)
        mock_redis.lrange.assert_called_once_with("task_list10", 0, -1)
        assert result == [1, 2, 3]


class TestGetTaskList:
    def test_returns_list_of_tasks(self, mock_redis):
        mock_redis.lrange.return_value = [1, 2]
        mock_redis.hgetall.side_effect = [{"title": "A"}, {"title": "B"}]

        result = TaskCaching.get_task_list(dept_id := 1)
        assert result == [{"title": "A"}, {"title": "B"}]

    def test_returns_empty_list_when_no_ids(self, mock_redis):
        mock_redis.lrange.return_value = []
        assert TaskCaching.get_task_list(1) == []


class TestAddTaskToPersonalList:
    def test_lpush_for_each_user(self, mock_redis):
        TaskCaching.add_task_to_personal_list(task_id = 7, user_ids = [1, 2])
        calls = mock_redis.lpush.call_args_list
        assert calls[0] == call("task_list:1", 7)
        assert calls[1] == call("task_list:2", 7)

    def test_user_id_cast_to_string_in_key(self, mock_redis):
        TaskCaching.add_task_to_personal_list(3, [ObjectId()])
        args, _ = mock_redis.lpush.call_args
        assert args[0].startswith("task_list:")


class TestGetTaskListPersonal:
    def test_returns_tasks_for_user(self, mock_redis):
        mock_redis.lrange.return_value = [10, 20]
        mock_redis.hgetall.side_effect = [{"title": "X"}, {"title": "Y"}]

        result = TaskCaching.get_task_list_personal(user_id = 5)
        assert result == [{"title": "X"}, {"title": "Y"}]

    def test_returns_empty_when_no_tasks(self, mock_redis):
        mock_redis.lrange.return_value = []
        assert TaskCaching.get_task_list_personal(5) == []

