from pymongo import MongoClient

client = MongoClient("mongodb://localhost:27017")
db = client["learning_assistant"]

# Delete all users
result = db.users.delete_many({})
print(f"✅ Deleted {result.deleted_count} users from database")

# Verify
count = db.users.count_documents({})
print(f"📊 Total users now: {count}")