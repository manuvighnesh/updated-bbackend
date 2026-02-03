# app/routes/progress.py - NEW FILE
# from fastapi import APIRouter, HTTPException
# from bson import ObjectId
# from datetime import datetime, timedelta
# from app.database import (
#     users_collection,
#     quiz_scores_collection,
#     user_course_progress_collection,
#     outputs_collection,
#     documents_collection
# )

# router = APIRouter()

# @router.get("/dashboard/{user_id}")
# async def get_dashboard_data(user_id: str):
#     """Get comprehensive dashboard data for user"""
#     try:
#         # Get user
#         user = users_collection.find_one({"_id": ObjectId(user_id)})
#         if not user:
#             raise HTTPException(status_code=404, detail="User not found")
        
#         # Get quiz scores
#         quiz_scores = list(quiz_scores_collection.find(
#             {"user_id": user_id},
#             sort=[("submitted_at", -1)]
#         ))
        
#         # Calculate quiz statistics
#         total_quizzes = len(quiz_scores)
#         if total_quizzes > 0:
#             avg_score = sum(s.get("percentage", 0) for s in quiz_scores) / total_quizzes
#             best_score = max((s.get("percentage", 0) for s in quiz_scores), default=0)
#             recent_scores = [s.get("percentage", 0) for s in quiz_scores[:5]]
#         else:
#             avg_score = best_score = 0
#             recent_scores = []
        
#         # Get course progress
#         course_progress = list(user_course_progress_collection.find({"user_id": user_id}))
        
#         # Calculate course statistics
#         total_courses = len(course_progress)
#         completed_courses = sum(1 for c in course_progress if c.get("completed", False))
#         in_progress_courses = total_courses - completed_courses
#         avg_progress = sum(c.get("progress", 0) for c in course_progress) / total_courses if total_courses > 0 else 0
        
#         # Get learning history
#         learning_history = list(outputs_collection.find(
#             {"$or": [
#                 {"user_id": user_id},
#                 {"document_id": {"$in": [str(doc["_id"]) for doc in documents_collection.find({"user_id": user_id})]}}
#             ]},
#             sort=[("created_at", -1)],
#             limit=20
#         ))
        
#         # Calculate streaks
#         streak_days = user.get("streak_days", 0)
#         last_login = user.get("last_login", datetime.now())
        
#         # Check if streak should continue
#         today = datetime.now().date()
#         last_login_date = last_login.date() if isinstance(last_login, datetime) else last_login
        
#         if (today - last_login_date).days == 1:
#             streak_days += 1
#         elif (today - last_login_date).days > 1:
#             streak_days = 1
        
#         # Update streak in database
#         users_collection.update_one(
#             {"_id": ObjectId(user_id)},
#             {"$set": {"streak_days": streak_days, "last_login": datetime.now()}}
#         )
        
#         # Get weekly activity
#         week_ago = datetime.now() - timedelta(days=7)
#         weekly_activity = list(outputs_collection.find({
#             "created_at": {"$gte": week_ago},
#             "$or": [
#                 {"user_id": user_id},
#                 {"document_id": {"$in": [str(doc["_id"]) for doc in documents_collection.find({"user_id": user_id})]}}
#             ]
#         }))
        
#         # Prepare response
#         return {
#             "user": {
#                 "name": user.get("name"),
#                 "email": user.get("email"),
#                 "points": user.get("points", 0),
#                 "streak_days": streak_days,
#                 "level": calculate_level(user.get("points", 0)),
#                 "interests": user.get("interests", []),
#                 "experience_level": user.get("experience_level", "beginner")
#             },
#             "quiz_stats": {
#                 "total_quizzes": total_quizzes,
#                 "average_score": round(avg_score, 2),
#                 "best_score": round(best_score, 2),
#                 "recent_scores": recent_scores,
#                 "quizzes_today": len([s for s in quiz_scores if s.get("submitted_at", datetime.now()).date() == today])
#             },
#             "course_stats": {
#                 "total_courses": total_courses,
#                 "completed_courses": completed_courses,
#                 "in_progress_courses": in_progress_courses,
#                 "average_progress": round(avg_progress, 2),
#                 "enrolled_courses": [c["course_title"] for c in course_progress[:5]]
#             },
#             "learning_activity": {
#                 "total_activities": len(learning_history),
#                 "weekly_activities": len(weekly_activity),
#                 "recent_activities": learning_history[:5],
#                 "today_activities": len([a for a in weekly_activity if a.get("created_at", datetime.now()).date() == today])
#             },
#             "achievements": {
#                 "quizzes_completed": total_quizzes >= 10,
#                 "courses_completed": completed_courses >= 3,
#                 "streak_7_days": streak_days >= 7,
#                 "streak_30_days": streak_days >= 30,
#                 "perfect_quiz": best_score >= 95
#             }
#         }
        
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))

# def calculate_level(points):
#     """Calculate user level based on points"""
#     if points < 100:
#         return "Beginner"
#     elif points < 500:
#         return "Intermediate"
#     elif points < 1000:
#         return "Advanced"
#     else:
#         return "Expert"

# @router.get("/progress-history/{user_id}")
# async def get_progress_history(user_id: str, days: int = 30):
#     """Get progress history for the last N days"""
#     try:
#         # Get date range
#         end_date = datetime.now()
#         start_date = end_date - timedelta(days=days)
        
#         # Get quiz scores in date range
#         quiz_history = list(quiz_scores_collection.find({
#             "user_id": user_id,
#             "submitted_at": {"$gte": start_date, "$lte": end_date}
#         }, sort=[("submitted_at", 1)]))
        
#         # Get course progress updates
#         course_history = list(user_course_progress_collection.find({
#             "user_id": user_id,
#             "last_accessed": {"$gte": start_date, "$lte": end_date}
#         }, sort=[("last_accessed", 1)]))
        
#         # Format data for charts
#         daily_progress = {}
#         for quiz in quiz_history:
#             date = quiz["submitted_at"].date().isoformat()
#             if date not in daily_progress:
#                 daily_progress[date] = {"quizzes": 0, "score": 0, "courses_accessed": 0}
#             daily_progress[date]["quizzes"] += 1
#             daily_progress[date]["score"] += quiz.get("percentage", 0)
        
#         for course in course_history:
#             date = course["last_accessed"].date().isoformat()
#             if date not in daily_progress:
#                 daily_progress[date] = {"quizzes": 0, "score": 0, "courses_accessed": 0}
#             daily_progress[date]["courses_accessed"] += 1
        
#         # Calculate average scores
#         for date in daily_progress:
#             if daily_progress[date]["quizzes"] > 0:
#                 daily_progress[date]["average_score"] = round(daily_progress[date]["score"] / daily_progress[date]["quizzes"], 2)
#             else:
#                 daily_progress[date]["average_score"] = 0
        
#         return {
#             "success": True,
#             "daily_progress": daily_progress,
#             "quiz_history": quiz_history[-10:],  # Last 10 quizzes
#             "course_history": course_history[-5:],  # Last 5 course updates
#             "date_range": {
#                 "start": start_date.isoformat(),
#                 "end": end_date.isoformat(),
#                 "days": days
#             }
#         }
        
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))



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
            elif isinstance(v, ObjectId):
                result[k] = str(v)
            elif isinstance(v, datetime):
                result[k] = v.isoformat()
            elif isinstance(v, dict):
                result[k] = convert_objectids_to_str(v)
            elif isinstance(v, list):
                result[k] = [convert_objectids_to_str(item) for item in v]
            else:
                result[k] = v
        return result
    elif isinstance(data, list):
        return [convert_objectids_to_str(item) for item in data]
    else:
        return str(data) if isinstance(data, ObjectId) else data

@router.get("/progress-history/{user_id}")
async def get_progress_history(user_id: str, days: int = 30):
    """Get progress history for the last N days"""
    try:
        # Get date range
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        # Get quiz scores in date range
        quiz_history = list(quiz_scores_collection.find({
            "user_id": user_id,
            "submitted_at": {"$gte": start_date, "$lte": end_date}
        }, sort=[("submitted_at", 1)]))
        
        # Get course progress updates
        course_history = list(user_course_progress_collection.find({
            "user_id": user_id,
            "last_accessed": {"$gte": start_date, "$lte": end_date}
        }, sort=[("last_accessed", 1)]))
        
        # Format data for charts
        daily_progress = {}
        
        # Process quiz history
        for quiz in quiz_history:
            quiz_date = quiz.get("submitted_at")
            if isinstance(quiz_date, datetime):
                date_key = quiz_date.date().isoformat()
            elif isinstance(quiz_date, str):
                date_key = quiz_date[:10]  # Get YYYY-MM-DD
            else:
                continue
                
            if date_key not in daily_progress:
                daily_progress[date_key] = {
                    "date": date_key,
                    "quizzes": 0,
                    "total_score": 0,
                    "courses_accessed": 0,
                    "time_spent": 0
                }
            
            daily_progress[date_key]["quizzes"] += 1
            daily_progress[date_key]["total_score"] += quiz.get("percentage", 0)
        
        # Process course history
        for course in course_history:
            course_date = course.get("last_accessed")
            if isinstance(course_date, datetime):
                date_key = course_date.date().isoformat()
            elif isinstance(course_date, str):
                date_key = course_date[:10]
            else:
                continue
                
            if date_key not in daily_progress:
                daily_progress[date_key] = {
                    "date": date_key,
                    "quizzes": 0,
                    "total_score": 0,
                    "courses_accessed": 0,
                    "time_spent": 0
                }
            
            daily_progress[date_key]["courses_accessed"] += 1
            daily_progress[date_key]["time_spent"] += course.get("time_spent", 0)
        
        # Calculate average scores
        for date_key in daily_progress:
            if daily_progress[date_key]["quizzes"] > 0:
                daily_progress[date_key]["average_score"] = round(
                    daily_progress[date_key]["total_score"] / daily_progress[date_key]["quizzes"], 
                    2
                )
            else:
                daily_progress[date_key]["average_score"] = 0
        
        # Convert to list sorted by date
        progress_list = sorted(
            [convert_objectids_to_str(data) for data in daily_progress.values()],
            key=lambda x: x["date"]
        )
        
        # Prepare quiz history for display
        formatted_quiz_history = []
        for quiz in quiz_history[-10:]:  # Last 10 quizzes
            quiz_data = convert_objectids_to_str(quiz)
            formatted_quiz_history.append({
                "date": quiz_data.get("submitted_at", "")[:10],
                "score": quiz_data.get("percentage", 0),
                "topic": quiz_data.get("topic", "Unknown"),
                "difficulty": quiz_data.get("difficulty", "medium")
            })
        
        # Prepare course history for display
        formatted_course_history = []
        for course in course_history[-5:]:  # Last 5 course updates
            course_data = convert_objectids_to_str(course)
            formatted_course_history.append({
                "date": course_data.get("last_accessed", "")[:10],
                "course_title": course_data.get("course_title", "Unknown"),
                "progress": course_data.get("progress", 0),
                "time_spent": course_data.get("time_spent", 0)
            })
        
        # Get user info for summary
        user = users_collection.find_one({"_id": ObjectId(user_id)})
        user_points = user.get("points", 0) if user else 0
        streak_days = user.get("streak_days", 0) if user else 0
        
        # Calculate learning consistency
        days_with_activity = len(progress_list)
        learning_consistency = round((days_with_activity / days) * 100, 2) if days > 0 else 0
        
        return convert_objectids_to_str({
            "success": True,
            "daily_progress": progress_list,
            "quiz_history": formatted_quiz_history,
            "course_history": formatted_course_history,
            "summary": {
                "date_range": {
                    "start": start_date.isoformat(),
                    "end": end_date.isoformat(),
                    "days": days
                },
                "total_activities": len(quiz_history) + len(course_history),
                "average_daily_activities": round((len(quiz_history) + len(course_history)) / max(days, 1), 2),
                "learning_consistency": learning_consistency,
                "streak_days": streak_days,
                "total_points": user_points
            }
        })
        
    except Exception as e:
        print(f"❌ Error in progress history: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to load progress history: {str(e)}")