from app.database.connections import get_db

class RequestLogging():
    def __init__(self):
        self.db = get_db()

    async def inser_log_to_db(self, data: dict):
        collection = self.db['request_logs']
        await collection.insert_one(data)