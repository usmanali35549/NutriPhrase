import os

# Production ready - use env vars
API_KEY = os.getenv("SPOONACULAR_API_KEY", "d2cdb39d47ba4fd1b62bf7f2b5eef265")
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")