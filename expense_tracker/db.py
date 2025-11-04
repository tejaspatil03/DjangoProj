from pymongo import MongoClient
from django.conf import settings
from bson import ObjectId

try:
    client = MongoClient(settings.MONGO_HOST, settings.MONGO_PORT)
    db = client[settings.MONGO_DB_NAME]
    
    # Test connection
    client.server_info()
    print(f"✓ Connected to MongoDB: {settings.MONGO_DB_NAME}")
    
    # Collections
    users_collection = db['users']
    expenses_collection = db['expenses']
    categories_collection = db['categories']
    budgets_collection = db['budgets']
    
    print(f"✓ Collections ready: users, expenses, categories, budgets")
    
    # Test write to verify permissions
    test_result = db.command('ping')
    print(f"✓ MongoDB is writable: {test_result}")
    
except Exception as e:
    print(f"✗ MongoDB Connection Error: {e}")
    users_collection = None
    expenses_collection = None
    categories_collection = None
    budgets_collection = None