# app/models/course_model.py - NEW FILE
from datetime import datetime
from typing import List, Dict, Any

class CourseRecommendation:
    def __init__(self, data: dict):
        self.user_id = data.get("user_id")
        self.recommendations = data.get("recommendations", [])
        self.generated_at = data.get("generated_at", datetime.now())
        self.based_on_interests = data.get("based_on_interests", [])
        self.based_on_goals = data.get("based_on_goals", [])
        
    def to_dict(self):
        return {
            "user_id": self.user_id,
            "recommendations": self.recommendations,
            "generated_at": self.generated_at,
            "based_on_interests": self.based_on_interests,
            "based_on_goals": self.based_on_goals
        }

class UserCourseProgress:
    def __init__(self, data: dict):
        self.user_id = data.get("user_id")
        self.course_id = data.get("course_id")
        self.course_title = data.get("course_title")
        self.progress = data.get("progress", 0)  # 0-100%
        self.completed = data.get("completed", False)
        self.enrolled_at = data.get("enrolled_at", datetime.now())
        self.last_accessed = data.get("last_accessed", datetime.now())
        self.quiz_scores = data.get("quiz_scores", [])
        self.time_spent = data.get("time_spent", 0)  # in minutes
        
    def to_dict(self):
        return {
            "user_id": self.user_id,
            "course_id": self.course_id,
            "course_title": self.course_title,
            "progress": self.progress,
            "completed": self.completed,
            "enrolled_at": self.enrolled_at,
            "last_accessed": self.last_accessed,
            "quiz_scores": self.quiz_scores,
            "time_spent": self.time_spent
        }