from pymongo import MongoClient
from config import MONGO_URI
from datetime import datetime

client = None
try:
    client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=2000)
    client.admin.command('ping')
except:
    pass

db = client["nutriphrase"] if client else None
col = db["history"] if db is not None else None

def save_history(data):
    if col is not None:
        try:
            data["timestamp"] = datetime.now().isoformat()
            col.insert_one(data)
        except Exception:
            pass

def get_history():
    if col is not None:
        try:
            return list(col.find({}, {"_id":0}).sort("timestamp", -1).limit(10))
        except Exception:
            pass
    return []