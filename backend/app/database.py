# # app/database.py - SIMPLIFIED (No password hashing)
# from pymongo import MongoClient
# from datetime import datetime
# from app.config import MONGO_URI

# client = MongoClient(MONGO_URI)
# db = client["learning_assistant"]

# # Collections
# users_collection = db["users"]
# documents_collection = db["documents"]
# outputs_collection = db["outputs"]
# quiz_scores_collection = db["quiz_scores"]
# learning_history_collection = db["learning_history"]
# user_progress_collection = db["user_progress"]

# # NO PASSWORD HASHING FUNCTIONS NEEDED



# # app/database.py - UPDATED
# from pymongo import MongoClient
# from app.config import MONGO_URI

# client = MongoClient(MONGO_URI)
# db = client["learning_assistant"]

# # Existing collections
# users_collection = db["users"]
# documents_collection = db["documents"]
# outputs_collection = db["outputs"]
# quiz_scores_collection = db["quiz_scores"]

# # NEW collections for course recommendations and progress tracking
# course_recommendations_collection = db["course_recommendations"]
# user_course_progress_collection = db["user_course_progress"]
# user_progress_collection = db["user_progress"]
# user_achievements_collection = db["user_achievements"]



# app/database.py - CORRECTED VERSION
from pymongo import MongoClient
from app.config import MONGO_URI

client = MongoClient(MONGO_URI)
db = client["learning_assistant"]

print(f"✅ Connected to MongoDB: {MONGO_URI}")
print(f"📊 Database: {db.name}")

# ========== EXISTING COLLECTIONS ==========
users_collection = db["users"]
documents_collection = db["documents"]
outputs_collection = db["outputs"]
quiz_scores_collection = db["quiz_scores"]

# Try to get learning_history, create if doesn't exist
try:
    learning_history_collection = db["learning_history"]
except:
    # Create the collection if it doesn't exist
    learning_history_collection = db.create_collection("learning_history")
    print("📚 Created learning_history collection")

# ========== NEW COLLECTIONS FOR COURSE SYSTEM ==========
# Try to get or create course-related collections
try:
    course_recommendations_collection = db["course_recommendations"]
except:
    course_recommendations_collection = db.create_collection("course_recommendations")
    print("📚 Created course_recommendations collection")

try:
    user_course_progress_collection = db["user_course_progress"]
except:
    user_course_progress_collection = db.create_collection("user_course_progress")
    print("📚 Created user_course_progress collection")

try:
    user_progress_collection = db["user_progress"]
except:
    user_progress_collection = db.create_collection("user_progress")
    print("📚 Created user_progress collection")

try:
    user_achievements_collection = db["user_achievements"]
except:
    user_achievements_collection = db.create_collection("user_achievements")
    print("📚 Created user_achievements collection")

# ========== PRINT ALL COLLECTIONS ==========
collections = db.list_collection_names()
print(f"📚 Collections loaded ({len(collections)} total):")
for collection in collections:
    count = db[collection].count_documents({})
    print(f"   • {collection}: {count} documents")