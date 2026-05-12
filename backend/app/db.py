from pymongo import MongoClient
from pymongo.errors import ConnectionFailure

from app.config import MONGO_URI, DB_NAME

# -----------------------------------
# MongoDB Client
# -----------------------------------
client = MongoClient(
    MONGO_URI,
    serverSelectionTimeoutMS=5000
)

# -----------------------------------
# Test Connection
# -----------------------------------
try:
    client.admin.command("ping")
    print("✅ MongoDB Connected")
except ConnectionFailure as e:
    print("❌ MongoDB Connection Failed:", e)

# -----------------------------------
# Database + Collections
# -----------------------------------
db = client[DB_NAME]

alerts_collection = db["alerts"]