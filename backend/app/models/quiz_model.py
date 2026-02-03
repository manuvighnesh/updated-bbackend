# app/models/quiz_model.py - NEW FILE
from datetime import datetime
from typing import List, Dict, Any

class QuizScore:
    def __init__(self, data: dict):
        self.user_id = data.get("user_id")
        self.document_id = data.get("document_id")
        self.topic = data.get("topic", "")
        self.score = data.get("score", 0)
        self.max_score = data.get("max_score", 0)
        self.percentage = data.get("percentage", 0)
        self.time_taken = data.get("time_taken", 0)  # in seconds
        self.difficulty = data.get("difficulty", "medium")
        self.questions = data.get("questions", [])
        self.user_answers = data.get("user_answers", [])
        self.correct_answers = data.get("correct_answers", [])
        self.incorrect_questions = data.get("incorrect_questions", [])
        self.submitted_at = data.get("submitted_at", datetime.now())
        
    def to_dict(self):
        return {
            "user_id": self.user_id,
            "document_id": self.document_id,
            "topic": self.topic,
            "score": self.score,
            "max_score": self.max_score,
            "percentage": self.percentage,
            "time_taken": self.time_taken,
            "difficulty": self.difficulty,
            "questions": self.questions,
            "user_answers": self.user_answers,
            "correct_answers": self.correct_answers,
            "incorrect_questions": self.incorrect_questions,
            "submitted_at": self.submitted_at
        }