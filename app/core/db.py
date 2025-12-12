# app/core/db.py
import os
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
MASTER_DB = os.getenv("MASTER_DB", "master_db")

client = AsyncIOMotorClient(MONGO_URI)
master_db = client[MASTER_DB]

# Master collection name
ORGS_COLLECTION = master_db["organizations"]  # stores org metadata + admin ref
