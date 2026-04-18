from app.database.connections import get_db

from app.utils.function_logging import log_function

class RequestLogging():
    def __init__(self):
        self.db = get_db()

    @log_function
    async def inser_log_to_db(self, data: dict):
        collection = self.db['request_logs']
        await collection.insert_one(data)

        return {'message': 'Log inserted successfully'}