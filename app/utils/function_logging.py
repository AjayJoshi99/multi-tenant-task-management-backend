import logging
import functools
import inspect
from pathlib import Path


log_file = Path("app/logs/all_logs.log")
log_file.parent.mkdir(parents=True, exist_ok=True)


logger = logging.getLogger("app_logger")
logger.setLevel(logging.INFO)


file_handler = logging.FileHandler(log_file)
formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
file_handler.setFormatter(formatter)
logger.addHandler(file_handler)


def log_function(func):
    @functools.wraps(func)
    async def async_wrapper(*args, **kwargs):
        logger.info(f"Function Start: {func.__name__} | Args: {args[1] if len(args)>1 else ' '} | Kwargs: {kwargs}   ")
        try:
            result = await func(*args, **kwargs)
            logger.info(f"Function Success: {func.__name__} | Result: {result}")
            return result
        except Exception as e:
            logger.error(f"Function Error: {func.__name__} | Exception: {str(e)}")
            raise e
        
    @functools.wraps(func)
    def sync_wrapper(*args, **kwargs):
        logger.info(f"Function Start: {func.__name__} | Args: {args[1] if len(args)>1 else ' '} | Kwargs: {kwargs}   ")
        try:
            result = func(*args, **kwargs)
            logger.info(f"Function Success: {func.__name__} | Result: {result}")
            return result
        except Exception as e:
            logger.error(f"Function Error: {func.__name__} | Exception: {str(e)}")
            raise e
    
    return async_wrapper if inspect.iscoroutinefunction(func) else sync_wrapper