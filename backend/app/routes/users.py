# # app/routes/users.py - SIMPLE VERSION
# from fastapi import APIRouter, Form, HTTPException
# from bson import ObjectId
# from datetime import datetime
# from app.database import users_collection

# router = APIRouter()

# def user_schema(user):
#     return {
#         "id": str(user["_id"]),
#         "name": user["name"],
#         "email": user["email"],
#         "age": user.get("age"),
#         "education_level": user.get("education_level"),
#         "learning_goals": user.get("learning_goals", []),
#         "interests": user.get("interests", []),
#         "experience_level": user.get("experience_level", "beginner"),
#         "created_at": user.get("created_at", datetime.now()),
#         "streak_days": user.get("streak_days", 0),
#         "total_learning_time": user.get("total_learning_time", 0),
#         "points": user.get("points", 0),
#         "completed_courses": user.get("completed_courses", []),
#         "mandatory_courses_progress": user.get("mandatory_courses_progress", {})
#     }

# @router.post("/signup")
# async def signup(
#     name: str = Form(...),
#     email: str = Form(...),
#     password: str = Form(...),
#     age: int = Form(None),
#     education_level: str = Form("high_school"),
#     learning_goals: str = Form(""),
#     interests: str = Form(""),
#     experience_level: str = Form("beginner")
# ):
#     # Check if user already exists
#     existing_user = users_collection.find_one({"email": email})
#     if existing_user:
#         raise HTTPException(status_code=400, detail="Email already registered")
    
#     # Parse comma-separated fields
#     goals_list = [goal.strip() for goal in learning_goals.split(",") if goal.strip()]
#     interests_list = [interest.strip() for interest in interests.split(",") if interest.strip()]
    
#     # Create user document - store password as plain text
#     user_doc = {
#         "name": name,
#         "email": email,
#         "password": password,  # Simple plain text password
#         "age": age,
#         "education_level": education_level,
#         "learning_goals": goals_list,
#         "interests": interests_list,
#         "experience_level": experience_level,
#         "created_at": datetime.now(),
#         "last_login": datetime.now(),
#         "streak_days": 0,
#         "total_learning_time": 0,
#         "points": 0,
#         "completed_courses": [],
#         "mandatory_courses_progress": {
#             "course_1": {"completed": False, "progress": 0},
#             "course_2": {"completed": False, "progress": 0}
#         }
#     }
    
#     result = users_collection.insert_one(user_doc)
#     user_doc["_id"] = result.inserted_id
    
#     return {
#         "user": user_schema(user_doc),
#         "message": "Account created successfully!"
#     }

# @router.post("/login")
# async def login(
#     email: str = Form(...),
#     password: str = Form(...)
# ):
#     # Find user
#     user = users_collection.find_one({"email": email})
#     if not user:
#         raise HTTPException(status_code=404, detail="User not found")
    
#     # SIMPLE PASSWORD CHECK - compare plain text
#     stored_password = user.get("password", "")
#     if stored_password != password:
#         raise HTTPException(status_code=401, detail="Invalid email or password")
    
#     # Update last login and check streak
#     last_login = user.get("last_login")
#     today = datetime.now().date()
    
#     if last_login:
#         last_login_date = last_login.date() if hasattr(last_login, 'date') else last_login
#         if (today - last_login_date).days == 1:
#             new_streak = user.get("streak_days", 0) + 1
#         elif (today - last_login_date).days > 1:
#             new_streak = 1
#         else:
#             new_streak = user.get("streak_days", 0)
#     else:
#         new_streak = 1
    
#     # Update user record
#     users_collection.update_one(
#         {"_id": user["_id"]},
#         {"$set": {
#             "last_login": datetime.now(),
#             "streak_days": new_streak
#         }}
#     )
    
#     user["streak_days"] = new_streak
#     user["last_login"] = datetime.now()
    
#     return {
#         "user": user_schema(user),
#         "message": "Login successful!"
#     }

# @router.get("/user/{user_id}")
# async def get_user(user_id: str):
#     try:
#         user = users_collection.find_one({"_id": ObjectId(user_id)})
#         if not user:
#             raise HTTPException(status_code=404, detail="User not found")
#         return {"user": user_schema(user)}
#     except:
#         raise HTTPException(status_code=400, detail="Invalid user ID")

# @router.post("/update-profile/{user_id}")
# async def update_profile(
#     user_id: str,
#     name: str = Form(None),
#     age: int = Form(None),
#     education_level: str = Form(None),
#     learning_goals: str = Form(None),
#     interests: str = Form(None),
#     experience_level: str = Form(None)
# ):
#     try:
#         update_data = {}
        
#         if name:
#             update_data["name"] = name
#         if age:
#             update_data["age"] = age
#         if education_level:
#             update_data["education_level"] = education_level
#         if learning_goals:
#             update_data["learning_goals"] = [goal.strip() for goal in learning_goals.split(",") if goal.strip()]
#         if interests:
#             update_data["interests"] = [interest.strip() for interest in interests.split(",") if interest.strip()]
#         if experience_level:
#             update_data["experience_level"] = experience_level
        
#         if update_data:
#             users_collection.update_one(
#                 {"_id": ObjectId(user_id)},
#                 {"$set": update_data}
#             )
        
#         user = users_collection.find_one({"_id": ObjectId(user_id)})
#         return {"user": user_schema(user), "message": "Profile updated successfully"}
        
#     except Exception as e:
#         raise HTTPException(status_code=400, detail=str(e))

# @router.get("/debug/users")
# async def debug_users():
#     """Debug endpoint to see all users"""
#     users = list(users_collection.find({}))
#     result = []
#     for user in users:
#         result.append({
#             "id": str(user["_id"]),
#             "email": user.get("email"),
#             "name": user.get("name"),
#             "password": user.get("password"),
#             "created_at": user.get("created_at")
#         })
#     return {"users": result, "count": len(result)}

# @router.post("/debug/reset-users")
# async def reset_users():
#     """Clear all users (for testing only)"""
#     result = users_collection.delete_many({})
#     return {"message": f"Deleted {result.deleted_count} users"}



from fastapi import APIRouter, Form, HTTPException
from bson import ObjectId
from datetime import datetime
from app.database import users_collection

router = APIRouter()

def user_schema(user):
    """Convert user document to response schema"""
    return {
        "id": str(user["_id"]),
        "name": user["name"],
        "email": user["email"],
        "age": user.get("age"),
        "education_level": user.get("education_level"),
        "learning_goals": user.get("learning_goals", []),
        "interests": user.get("interests", []),
        "experience_level": user.get("experience_level", "beginner"),
        "created_at": user.get("created_at", datetime.now()),
        "last_login": user.get("last_login", datetime.now()),
        "streak_days": user.get("streak_days", 0),
        "total_learning_time": user.get("total_learning_time", 0),
        "points": user.get("points", 0),
        "completed_courses": user.get("completed_courses", []),
        "mandatory_courses_progress": user.get("mandatory_courses_progress", {})
    }

@router.post("/signup")
async def signup(
    name: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    age: int = Form(None),
    education_level: str = Form("high_school"),
    learning_goals: str = Form(""),
    interests: str = Form(""),
    experience_level: str = Form("beginner")
):
    # Check if user already exists
    existing_user = users_collection.find_one({"email": email})
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Parse comma-separated fields
    goals_list = [goal.strip() for goal in learning_goals.split(",") if goal.strip()]
    interests_list = [interest.strip() for interest in interests.split(",") if interest.strip()]
    
    # Create user document
    user_doc = {
        "name": name,
        "email": email,
        "password": password,  # Simple plain text password (for now)
        "age": age,
        "education_level": education_level,
        "learning_goals": goals_list,
        "interests": interests_list,
        "experience_level": experience_level,
        "created_at": datetime.now(),
        "last_login": datetime.now(),
        "streak_days": 0,
        "total_learning_time": 0,
        "points": 0,
        "completed_courses": [],
        "mandatory_courses_progress": {
            "course_1": {"completed": False, "progress": 0},
            "course_2": {"completed": False, "progress": 0}
        }
    }
    
    result = users_collection.insert_one(user_doc)
    user_doc["_id"] = result.inserted_id
    
    return {
        "success": True,
        "user": user_schema(user_doc),
        "message": "Account created successfully!"
    }

@router.post("/login")
async def login(
    email: str = Form(...),
    password: str = Form(...)
):
    # Find user
    user = users_collection.find_one({"email": email})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Simple password check
    stored_password = user.get("password", "")
    if stored_password != password:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    # Update last login and check streak
    last_login = user.get("last_login")
    today = datetime.now().date()
    
    if last_login:
        if isinstance(last_login, datetime):
            last_login_date = last_login.date()
        else:
            try:
                last_login_date = datetime.fromisoformat(str(last_login).replace('Z', '+00:00')).date()
            except:
                last_login_date = today
        
        if (today - last_login_date).days == 1:
            new_streak = user.get("streak_days", 0) + 1
        elif (today - last_login_date).days > 1:
            new_streak = 1
        else:
            new_streak = user.get("streak_days", 0)
    else:
        new_streak = 1
    
    # Update user record
    users_collection.update_one(
        {"_id": user["_id"]},
        {"$set": {
            "last_login": datetime.now(),
            "streak_days": new_streak
        }}
    )
    
    user["streak_days"] = new_streak
    user["last_login"] = datetime.now()
    
    return {
        "success": True,
        "user": user_schema(user),
        "message": "Login successful!"
    }

@router.get("/user/{user_id}")
async def get_user(user_id: str):
    try:
        user = users_collection.find_one({"_id": ObjectId(user_id)})
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        return {"success": True, "user": user_schema(user)}
    except:
        raise HTTPException(status_code=400, detail="Invalid user ID")

@router.post("/update-profile/{user_id}")
async def update_profile(
    user_id: str,
    name: str = Form(None),
    age: int = Form(None),
    education_level: str = Form(None),
    learning_goals: str = Form(None),
    interests: str = Form(None),
    experience_level: str = Form(None)
):
    """Update user profile"""
    try:
        update_data = {}
        
        if name:
            update_data["name"] = name
        if age:
            update_data["age"] = age
        if education_level:
            update_data["education_level"] = education_level
        if learning_goals:
            update_data["learning_goals"] = [goal.strip() for goal in learning_goals.split(",") if goal.strip()]
        if interests:
            update_data["interests"] = [interest.strip() for interest in interests.split(",") if interest.strip()]
        if experience_level:
            update_data["experience_level"] = experience_level
        
        if update_data:
            update_data["updated_at"] = datetime.now()
            users_collection.update_one(
                {"_id": ObjectId(user_id)},
                {"$set": update_data}
            )
        
        user = users_collection.find_one({"_id": ObjectId(user_id)})
        return {
            "success": True,
            "user": user_schema(user), 
            "message": "Profile updated successfully"
        }
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/update-interests/{user_id}")
async def update_interests(
    user_id: str,
    interests: str = Form(...)
):
    """Update only user interests"""
    try:
        interests_list = [interest.strip() for interest in interests.split(",") if interest.strip()]
        
        users_collection.update_one(
            {"_id": ObjectId(user_id)},
            {"$set": {
                "interests": interests_list,
                "updated_at": datetime.now()
            }}
        )
        
        user = users_collection.find_one({"_id": ObjectId(user_id)})
        return {
            "success": True,
            "user": user_schema(user),
            "message": "Interests updated successfully"
        }
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/debug/users")
async def debug_users():
    """Debug endpoint to see all users"""
    users = list(users_collection.find({}))
    result = []
    for user in users:
        result.append({
            "id": str(user["_id"]),
            "email": user.get("email"),
            "name": user.get("name"),
            "password": user.get("password"),
            "created_at": user.get("created_at"),
            "interests": user.get("interests", [])
        })
    return {"success": True, "users": result, "count": len(result)}

@router.post("/debug/reset-users")
async def reset_users():
    """Clear all users (for testing only)"""
    result = users_collection.delete_many({})
    return {"success": True, "message": f"Deleted {result.deleted_count} users"}