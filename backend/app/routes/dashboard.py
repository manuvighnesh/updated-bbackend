# from fastapi import APIRouter, HTTPException
# from bson import ObjectId
# from datetime import datetime, timedelta
# from app.database import (
#     users_collection, 
#     course_recommendations_collection,
#     user_course_progress_collection,
#     quiz_scores_collection,
#     user_progress_collection,
#     user_achievements_collection,
#     learning_history_collection,
#     outputs_collection,
#     documents_collection
# )

# router = APIRouter()

# def convert_objectids_to_str(data):
#     """Recursively convert ObjectId to string in dictionaries"""
#     if isinstance(data, dict):
#         result = {}
#         for k, v in data.items():
#             if k == '_id' and isinstance(v, ObjectId):
#                 result[k] = str(v)
#             elif k == 'user_id' and isinstance(v, ObjectId):
#                 result[k] = str(v)
#             elif k == 'document_id' and isinstance(v, ObjectId):
#                 result[k] = str(v)
#             elif isinstance(v, ObjectId):
#                 result[k] = str(v)
#             elif isinstance(v, datetime):
#                 result[k] = v.isoformat()
#             elif isinstance(v, dict):
#                 result[k] = convert_objectids_to_str(v)
#             elif isinstance(v, list):
#                 result[k] = [
#                     convert_objectids_to_str(item) if isinstance(item, dict) else 
#                     (str(item) if isinstance(item, ObjectId) else 
#                     (item.isoformat() if isinstance(item, datetime) else item))
#                     for item in v
#                 ]
#             else:
#                 result[k] = v
#         return result
#     elif isinstance(data, list):
#         return [convert_objectids_to_str(item) for item in data]
#     else:
#         return str(data) if isinstance(data, ObjectId) else data

# @router.get("/dashboard/{user_id}")
# async def get_dashboard(user_id: str):
#     """Get comprehensive dashboard data for user"""
#     try:
#         print(f"📊 Loading dashboard for user: {user_id}")
        
#         # Get user data
#         user = users_collection.find_one({"_id": ObjectId(user_id)})
#         if not user:
#             raise HTTPException(status_code=404, detail="User not found")
        
#         # Convert ObjectId to string
#         user_data = convert_objectids_to_str(user)
        
#         # Get course progress stats
#         user_progress = list(user_course_progress_collection.find({"user_id": user_id}))
#         total_courses = len(user_progress)
#         completed_courses = sum(1 for p in user_progress if p.get('completed', False))
#         average_progress = sum(p.get('progress', 0) for p in user_progress) / total_courses if total_courses > 0 else 0
        
#         # Get quiz scores
#         quiz_scores = list(quiz_scores_collection.find({"user_id": user_id}))
#         total_quizzes = len(quiz_scores)
#         if total_quizzes > 0:
#             quiz_percentages = [s.get("percentage", 0) for s in quiz_scores]
#             avg_quiz_score = sum(quiz_percentages) / total_quizzes
#             best_quiz_score = max(quiz_percentages)
#         else:
#             avg_quiz_score = 0
#             best_quiz_score = 0
        
#         # Get learning history
#         today = datetime.now().date()
#         week_ago = datetime.now() - timedelta(days=7)
        
#         # Get user's documents
#         user_docs = list(documents_collection.find({"user_id": user_id}))
        
#         # Get recent activities
#         recent_activities = []
#         for doc in user_docs[:5]:  # Limit to 5 most recent
#             doc_outputs = list(outputs_collection.find({"document_id": str(doc["_id"])}).sort("created_at", -1).limit(3))
#             for output in doc_outputs:
#                 recent_activities.append({
#                     "feature": output.get("feature", "unknown"),
#                     "topic": output.get("topic", ""),
#                     "created_at": output.get("created_at", datetime.now()),
#                     "document_name": doc.get("filename", "Unknown")
#                 })
        
#         # Calculate streaks
#         streak_days = user.get("streak_days", 0)
#         last_login = user.get("last_login", datetime.now())
        
#         if isinstance(last_login, str):
#             try:
#                 last_login = datetime.fromisoformat(last_login.replace('Z', '+00:00'))
#             except:
#                 last_login = datetime.now()
        
#         last_login_date = last_login.date()
#         if (today - last_login_date).days == 1:
#             streak_days += 1
#         elif (today - last_login_date).days > 1:
#             streak_days = 1
        
#         # Update streak in database
#         users_collection.update_one(
#             {"_id": ObjectId(user_id)},
#             {"$set": {"streak_days": streak_days, "last_login": datetime.now()}}
#         )
        
#         # Get weekly activity count
#         weekly_activities = list(outputs_collection.find({
#             "created_at": {"$gte": week_ago},
#             "$or": [
#                 {"user_id": user_id},
#                 {"document_id": {"$in": [str(doc["_id"]) for doc in user_docs]}}
#             ]
#         }))
        
#         # Calculate total learning time (estimate based on activities)
#         total_learning_time = len(weekly_activities) * 15  # Estimate 15 minutes per activity
        
#         # Calculate points
#         user_points = user.get("points", 0)
        
#         # Determine level
#         if user_points < 100:
#             level = "Beginner"
#         elif user_points < 500:
#             level = "Intermediate"
#         elif user_points < 1000:
#             level = "Advanced"
#         else:
#             level = "Expert"
        
#         # Get achievements
#         achievements = {
#             "quizzes_completed": total_quizzes >= 5,
#             "courses_completed": completed_courses >= 3,
#             "streak_7_days": streak_days >= 7,
#             "streak_30_days": streak_days >= 30,
#             "perfect_quiz": best_quiz_score >= 95,
#             "course_master": completed_courses >= 5,
#             "weekly_learner": len(weekly_activities) >= 7
#         }
        
#         # Prepare response
#         response = {
#             "success": True,
#             "user": {
#                 "id": str(user["_id"]),
#                 "name": user.get("name"),
#                 "email": user.get("email"),
#                 "points": user_points,
#                 "streak_days": streak_days,
#                 "level": level,
#                 "interests": user.get("interests", []),
#                 "experience_level": user.get("experience_level", "beginner"),
#                 "learning_goals": user.get("learning_goals", [])
#             },
#             "quiz_stats": {
#                 "total_quizzes": total_quizzes,
#                 "average_score": round(avg_quiz_score, 2),
#                 "best_score": round(best_quiz_score, 2),
#                 "recent_scores": quiz_percentages[-5:] if quiz_percentages else [],
#                 "quizzes_today": len([s for s in quiz_scores if s.get("submitted_at", datetime.now()).date() == today])
#             },
#             "course_stats": {
#                 "total_courses": total_courses,
#                 "completed_courses": completed_courses,
#                 "in_progress_courses": total_courses - completed_courses,
#                 "average_progress": round(average_progress, 2),
#                 "total_learning_time": total_learning_time,  # minutes
#                 "enrolled_courses": [p["course_title"] for p in user_progress[:5]]
#             },
#             "learning_activity": {
#                 "total_activities": len(recent_activities),
#                 "weekly_activities": len(weekly_activities),
#                 "recent_activities": recent_activities[:10],
#                 "today_activities": len([a for a in weekly_activities if a.get("created_at", datetime.now()).date() == today])
#             },
#             "achievements": achievements
#         }
        
#         return convert_objectids_to_str(response)
        
#     except Exception as e:
#         print(f"❌ Error in dashboard: {e}")
#         raise HTTPException(status_code=500, detail=f"Failed to load dashboard: {str(e)}")



# backend/app/routes/dashboard.py - COMPLETE UPDATED FILE
from fastapi import APIRouter, HTTPException
from bson import ObjectId
from datetime import datetime, timedelta
from app.database import (
    users_collection,
    quiz_scores_collection,
    user_course_progress_collection,
    outputs_collection,
    documents_collection
)

router = APIRouter()

def convert_objectids_to_str(data):
    """Recursively convert ObjectId to string in dictionaries"""
    if isinstance(data, dict):
        result = {}
        for k, v in data.items():
            if k == '_id' and isinstance(v, ObjectId):
                result[k] = str(v)
            elif k == 'user_id' and isinstance(v, ObjectId):
                result[k] = str(v)
            elif k == 'document_id' and isinstance(v, ObjectId):
                result[k] = str(v)
            elif isinstance(v, ObjectId):
                result[k] = str(v)
            elif isinstance(v, datetime):
                result[k] = v.isoformat()
            elif isinstance(v, dict):
                result[k] = convert_objectids_to_str(v)
            elif isinstance(v, list):
                result[k] = [
                    convert_objectids_to_str(item) if isinstance(item, dict) else 
                    (str(item) if isinstance(item, ObjectId) else 
                    (item.isoformat() if isinstance(item, datetime) else item))
                    for item in v
                ]
            else:
                result[k] = v
        return result
    elif isinstance(data, list):
        return [convert_objectids_to_str(item) for item in data]
    else:
        return str(data) if isinstance(data, ObjectId) else data

@router.get("/dashboard/{user_id}")
async def get_dashboard(user_id: str):
    """Get comprehensive dashboard data for user"""
    try:
        print(f"📊 Loading dashboard for user: {user_id}")
        
        # Get user data
        user = users_collection.find_one({"_id": ObjectId(user_id)})
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Get course progress stats
        user_progress = list(user_course_progress_collection.find({"user_id": user_id}))
        total_courses = len(user_progress)
        completed_courses = sum(1 for p in user_progress if p.get('completed', False))
        average_progress = sum(p.get('progress', 0) for p in user_progress) / total_courses if total_courses > 0 else 0
        
        # ========== FIXED: PROPER QUIZ SCORE CALCULATIONS ==========
        # Get quiz scores
        quiz_scores = list(quiz_scores_collection.find({"user_id": user_id}))
        total_quizzes = len(quiz_scores)
        
        # Initialize with 0 for no quizzes
        avg_quiz_score = 0
        best_quiz_score = 0
        quiz_percentages = []
        
        # Only calculate if there are actual quizzes
        if total_quizzes > 0:
            quiz_percentages = [s.get("percentage", 0) for s in quiz_scores]
            avg_quiz_score = sum(quiz_percentages) / total_quizzes
            best_quiz_score = max(quiz_percentages) if quiz_percentages else 0
        
        # Get learning history
        today = datetime.now().date()
        week_ago = datetime.now() - timedelta(days=7)
        
        # Get user's documents
        user_docs = list(documents_collection.find({"user_id": user_id}))
        
        # Get recent activities
        recent_activities = []
        for doc in user_docs[:5]:  # Limit to 5 most recent
            doc_outputs = list(outputs_collection.find({"document_id": str(doc["_id"])}).sort("created_at", -1).limit(3))
            for output in doc_outputs:
                recent_activities.append({
                    "feature": output.get("feature", "unknown"),
                    "topic": output.get("topic", ""),
                    "created_at": output.get("created_at", datetime.now()),
                    "document_name": doc.get("filename", "Unknown")
                })
        
        # Calculate streaks
        streak_days = user.get("streak_days", 0)
        last_login = user.get("last_login", datetime.now())
        
        if isinstance(last_login, str):
            try:
                last_login = datetime.fromisoformat(last_login.replace('Z', '+00:00'))
            except:
                last_login = datetime.now()
        
        last_login_date = last_login.date()
        if (today - last_login_date).days == 1:
            streak_days += 1
        elif (today - last_login_date).days > 1:
            streak_days = 1
        
        # Update streak in database
        users_collection.update_one(
            {"_id": ObjectId(user_id)},
            {"$set": {"streak_days": streak_days, "last_login": datetime.now()}}
        )
        
        # Get weekly activity count
        weekly_activities = list(outputs_collection.find({
            "created_at": {"$gte": week_ago},
            "$or": [
                {"user_id": user_id},
                {"document_id": {"$in": [str(doc["_id"]) for doc in user_docs]}}
            ]
        }))
        
        # Calculate total learning time (estimate based on activities)
        total_learning_time = len(weekly_activities) * 15  # Estimate 15 minutes per activity
        
        # Calculate points
        user_points = user.get("points", 0)
        
        # Determine level
        if user_points < 100:
            level = "Beginner"
        elif user_points < 500:
            level = "Intermediate"
        elif user_points < 1000:
            level = "Advanced"
        else:
            level = "Expert"
        
        # Get achievements
        achievements = {
            "quizzes_completed": total_quizzes >= 5,
            "courses_completed": completed_courses >= 3,
            "streak_7_days": streak_days >= 7,
            "streak_30_days": streak_days >= 30,
            "perfect_quiz": best_quiz_score >= 95 and total_quizzes > 0,  # FIXED: Only if quizzes exist
            "course_master": completed_courses >= 5,
            "weekly_learner": len(weekly_activities) >= 7
        }
        
        # Prepare response with FIXED data
        response = {
            "success": True,
            "user": {
                "id": str(user["_id"]),
                "name": user.get("name"),
                "email": user.get("email"),
                "points": user_points,
                "streak_days": streak_days,
                "level": level,
                "interests": user.get("interests", []),
                "experience_level": user.get("experience_level", "beginner"),
                "learning_goals": user.get("learning_goals", [])
            },
            "quiz_stats": {
                "total_quizzes": total_quizzes,
                "average_score": round(avg_quiz_score, 2),  # FIXED: Will be 0 if no quizzes
                "best_score": round(best_quiz_score, 2),    # FIXED: Will be 0 if no quizzes
                "recent_scores": quiz_percentages[-5:] if quiz_percentages else [],
                "quizzes_today": len([s for s in quiz_scores if s.get("submitted_at", datetime.now()).date() == today])
            },
            "course_stats": {
                "total_courses": total_courses,
                "completed_courses": completed_courses,
                "in_progress_courses": total_courses - completed_courses,
                "average_progress": round(average_progress, 2),
                "total_learning_time": total_learning_time,  # minutes
                "enrolled_courses": [p["course_title"] for p in user_progress[:5]]
            },
            "learning_activity": {
                "total_activities": len(recent_activities),
                "weekly_activities": len(weekly_activities),
                "recent_activities": recent_activities[:10],
                "today_activities": len([a for a in weekly_activities if a.get("created_at", datetime.now()).date() == today])
            },
            "achievements": achievements
        }
        
        return convert_objectids_to_str(response)
        
    except Exception as e:
        print(f"❌ Error in dashboard: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to load dashboard: {str(e)}")