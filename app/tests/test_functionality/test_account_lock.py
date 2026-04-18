import pytest
from unittest.mock import MagicMock, patch
from fastapi import HTTPException

from app.utils.account_lock_redis import (
    check_account_locked,
    increment_failed_attempts,
    reset_failed_attempts
)


@patch("app.utils.account_lock_redis.redis_server")
def test_check_account_locked_not_locked(mock_redis):
    mock_redis.get.return_value = None
    check_account_locked("test@example.com")
    mock_redis.get.assert_called_once_with("account_lock:test@example.com")


@patch("app.utils.account_lock_redis.redis_server")
def test_check_account_locked_locked(mock_redis):
    mock_redis.get.return_value = b"3"
    mock_redis.ttl.return_value = 120

    with pytest.raises(HTTPException) as exc:
        check_account_locked("test@example.com")

    assert exc.value.status_code == 429
    assert "Account locked" in exc.value.detail

    mock_redis.get.assert_called_once_with("account_lock:test@example.com")
    mock_redis.ttl.assert_called_once_with("account_lock:test@example.com")


@patch("app.utils.account_lock_redis.redis_server")
def test_increment_failed_attempts_first_time(mock_redis):
    mock_redis.incr.return_value = 1

    result = increment_failed_attempts("test@example.com")

    assert result == 1
    mock_redis.incr.assert_called_once_with("account_lock:test@example.com")
    mock_redis.expire.assert_called_once_with("account_lock:test@example.com", 900)


@patch("app.utils.account_lock_redis.redis_server")
def test_increment_failed_attempts_multiple(mock_redis):
    mock_redis.incr.return_value = 2

    result = increment_failed_attempts("test@example.com")

    assert result == 2
    mock_redis.incr.assert_called_once_with("account_lock:test@example.com")
    mock_redis.expire.assert_not_called()


@patch("app.utils.account_lock_redis.redis_server")
def test_reset_failed_attempts(mock_redis):
    reset_failed_attempts("test@example.com")
    mock_redis.delete.assert_called_once_with("account_lock:test@example.com")