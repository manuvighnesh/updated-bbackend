# app/models/user_model.py - NEW FILE
from datetime import datetime
from typing import Optional, List

class UserProfile:
    def __init__(self, data: dict):
        self.name = data.get("name", "")
        self.email = data.get("email", "")
        self.password_hash = data.get("password_hash", "")
        self.age = data.get("age")
        self.education_level = data.get("education_level", "")
        self.learning_goals = data.get("learning_goals", [])
        self.interests = data.get("interests", [])
        self.experience_level = data.get("experience_level", "beginner")
        self.created_at = data.get("created_at", datetime.now())
        self.last_login = data.get("last_login")
        self.streak_days = data.get("streak_days", 0)
        self.total_learning_time = data.get("total_learning_time", 0)
        self.points = data.get("points", 0)
        self.completed_courses = data.get("completed_courses", [])
        self.mandatory_courses_progress = data.get("mandatory_courses_progress", {})
        
    def to_dict(self):
        return {
            "name": self.name,
            "email": self.email,
            "age": self.age,
            "education_level": self.education_level,
            "learning_goals": self.learning_goals,
            "interests": self.interests,
            "experience_level": self.experience_level,
            "created_at": self.created_at,
            "last_login": self.last_login,
            "streak_days": self.streak_days,
            "total_learning_time": self.total_learning_time,
            "points": self.points,
            "completed_courses": self.completed_courses,
            "mandatory_courses_progress": self.mandatory_courses_progress
        }