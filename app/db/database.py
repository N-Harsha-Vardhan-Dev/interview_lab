from motor.motor_asyncio import AsyncIOMotorClient
import os

MONGO_URL = os.getenv("MONGO_URL", "mongodb+srv://harshalearning9_db_user:harsha09@interviewlab.an0ongk.mongodb.net/?appName=interviewlab")

client = AsyncIOMotorClient(MONGO_URL)
db = client["interview_lab"]

users_collection = db["users"]
interviews_collection = db["interviews"]