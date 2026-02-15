from motor.motor_asyncio import AsyncIOMotorClient

from vidya.settings import settings

client = AsyncIOMotorClient(settings.MONGO_URL)
db = client['vidya']
sale_text_collection = db['sale_texts']
