# # app/routes/courses.py - NEW FILE
# from fastapi import APIRouter, HTTPException, Form
# from bson import ObjectId
# import pandas as pd
# import numpy as np
# from sklearn.feature_extraction.text import TfidfVectorizer
# from sklearn.metrics.pairwise import cosine_similarity
# import json
# import re
# from datetime import datetime
# import os
# from app.database import (
#     users_collection, 
#     course_recommendations_collection,
#     user_course_progress_collection,
#     quiz_scores_collection
# )

# router = APIRouter()

# # Load course data
# DATA_PATH = "data/Coursera.csv"

# # Global variables for course data
# course_data = None
# tfidf = None
# tfidf_matrix = None

# @router.on_event("startup")
# async def startup_event():
#     """Initialize course recommendation system"""
#     global course_data, tfidf, tfidf_matrix
    
#     try:
#         if os.path.exists(DATA_PATH):
#             print("📚 Loading course data...")
#             course_data = load_course_data()
#             tfidf, tfidf_matrix = build_tfidf_model(course_data)
#             print(f"✅ Course recommender initialized with {len(course_data)} courses")
#         else:
#             print("⚠️ Warning: Course data not found at", DATA_PATH)
#             print("   Please download Coursera.csv and place in backend/data/")
#             # Create sample data for development
#             course_data = create_sample_data()
#             tfidf, tfidf_matrix = build_tfidf_model(course_data)
#     except Exception as e:
#         print(f"❌ Error initializing course recommender: {e}")

# def create_sample_data():
#     """Create sample course data for development"""
#     sample_data = {
#         'Course Name': [
#             'Introduction to Python Programming',
#             'Machine Learning Fundamentals',
#             'Web Development Bootcamp',
#             'Data Science with Python',
#             'Artificial Intelligence A-Z',
#             'Full Stack Web Development',
#             'Cybersecurity Fundamentals',
#             'Cloud Computing Basics',
#             'Mobile App Development',
#             'Database Management Systems'
#         ],
#         'University': [
#             'University of Michigan',
#             'Stanford University',
#             'MIT',
#             'Harvard University',
#             'University of Toronto',
#             'UC Berkeley',
#             'Carnegie Mellon',
#             'University of Washington',
#             'Georgia Tech',
#             'University of Illinois'
#         ],
#         'Difficulty Level': [
#             'Beginner', 'Intermediate', 'Beginner', 'Intermediate',
#             'Advanced', 'Intermediate', 'Beginner', 'Beginner',
#             'Intermediate', 'Beginner'
#         ],
#         'Course Rating': [4.8, 4.7, 4.6, 4.5, 4.9, 4.4, 4.3, 4.2, 4.1, 4.0],
#         'Course URL': ['#' for _ in range(10)],
#         'Course Description': [
#             'Learn Python programming from scratch',
#             'Introduction to machine learning concepts',
#             'Build modern web applications',
#             'Data analysis and visualization with Python',
#             'Complete AI course from basics to advanced',
#             'Frontend and backend web development',
#             'Cybersecurity principles and practices',
#             'Introduction to cloud computing',
#             'Develop mobile apps for iOS and Android',
#             'Database design and SQL programming'
#         ],
#         'Skills': [
#             'Python, Programming, Computer Science',
#             'Machine Learning, Python, Statistics',
#             'HTML, CSS, JavaScript, React',
#             'Data Science, Python, Pandas, NumPy',
#             'AI, Machine Learning, Deep Learning',
#             'Node.js, React, MongoDB, Express',
#             'Cybersecurity, Network Security',
#             'Cloud, AWS, Azure, Google Cloud',
#             'React Native, Flutter, Mobile Development',
#             'SQL, Database, MySQL, PostgreSQL'
#         ]
#     }
    
#     df = pd.DataFrame(sample_data)
#     df['combined_features'] = (
#         df['Course Name'].str.lower() + ' ' +
#         df['Course Description'].str.lower() + ' ' +
#         df['Skills'].str.lower()
#     )
#     return df

# def load_course_data():
#     """Load and prepare course data from CSV"""
#     data = pd.read_csv(DATA_PATH)
    
#     # Clean text
#     def clean_text(text):
#         if pd.isna(text):
#             return ""
#         text = str(text).lower()
#         text = re.sub(r'[^\w\s]', ' ', text)
#         text = re.sub(r'\s+', ' ', text).strip()
#         return text
    
#     # Handle missing values
#     data['Course Rating'] = pd.to_numeric(data['Course Rating'], errors='coerce').fillna(0)
#     data['Skills'] = data['Skills'].fillna('')
#     data['Course Description'] = data['Course Description'].fillna('')
    
#     # Combine features for recommendations
#     data['combined_features'] = (
#         data['Course Name'].apply(clean_text) + ' ' +
#         data['Course Description'].apply(clean_text) + ' ' +
#         data['Skills'].apply(clean_text)
#     )
    
#     return data

# def build_tfidf_model(data):
#     """Build TF-IDF model for course recommendations"""
#     tfidf = TfidfVectorizer(max_features=1500, stop_words='english')
#     tfidf_matrix = tfidf.fit_transform(data['combined_features'])
#     return tfidf, tfidf_matrix

# def recommend_courses_by_profile(interests, top_n=10):
#     """Recommend courses based on user interests"""
#     if course_data is None or tfidf is None:
#         return []
    
#     # Combine interests into a single string
#     if isinstance(interests, list):
#         interests_text = ' '.join(interests).lower()
#     else:
#         interests_text = str(interests).lower()
    
#     # Transform user interests to TF-IDF
#     user_vector = tfidf.transform([interests_text])
    
#     # Calculate similarity
#     similarities = cosine_similarity(user_vector, tfidf_matrix).flatten()
    
#     # Get top N courses
#     top_indices = similarities.argsort()[-top_n:][::-1]
    
#     recommendations = []
#     for idx in top_indices:
#         course = course_data.iloc[idx]
#         recommendations.append({
#             "course_id": int(idx),
#             "title": course['Course Name'],
#             "university": course['University'],
#             "difficulty": course['Difficulty Level'],
#             "rating": float(course['Course Rating']) if pd.notna(course['Course Rating']) else 0.0,
#             "url": course['Course URL'],
#             "description": course['Course Description'][:150] + "..." if len(course['Course Description']) > 150 else course['Course Description'],
#             "skills": course['Skills'] if pd.notna(course['Skills']) else "",
#             "match_score": float(similarities[idx]),
#             "enrolled": False
#         })
    
#     return recommendations

# @router.post("/generate-recommendations")
# async def generate_recommendations(user_id: str = Form(...)):
#     """Generate course recommendations for user"""
#     try:
#         # Get user data
#         user = users_collection.find_one({"_id": ObjectId(user_id)})
#         if not user:
#             raise HTTPException(status_code=404, detail="User not found")
        
#         # Get user interests and goals
#         interests = user.get('interests', [])
#         goals = user.get('learning_goals', [])
        
#         if not interests:
#             interests = ["programming", "technology"]  # Default interests
        
#         # Generate recommendations
#         combined = interests + goals
#         recommendations = recommend_courses_by_profile(combined, top_n=10)
        
#         # Check which courses user is already enrolled in
#         user_progress = list(user_course_progress_collection.find({"user_id": user_id}))
#         enrolled_courses = {p['course_title'] for p in user_progress}
        
#         for rec in recommendations:
#             rec['enrolled'] = rec['title'] in enrolled_courses
        
#         # Save to database
#         recommendation_doc = {
#             "user_id": user_id,
#             "recommendations": recommendations,
#             "generated_at": datetime.now(),
#             "based_on": {
#                 "interests": interests,
#                 "goals": goals
#             }
#         }
        
#         result = course_recommendations_collection.insert_one(recommendation_doc)
        
#         return {
#             "success": True,
#             "message": "Recommendations generated successfully",
#             "recommendation_id": str(result.inserted_id),
#             "recommendations": recommendations,
#             "count": len(recommendations)
#         }
        
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))

# @router.get("/get-recommendations/{user_id}")
# async def get_recommendations(user_id: str):
#     """Get saved recommendations for user"""
#     try:
#         # Get latest recommendations
#         recs = list(course_recommendations_collection.find(
#             {"user_id": user_id},
#             sort=[("generated_at", -1)],
#             limit=1
#         ))
        
#         if recs:
#             recommendations = recs[0].get("recommendations", [])
            
#             # Check enrollment status
#             user_progress = list(user_course_progress_collection.find({"user_id": user_id}))
#             enrolled_courses = {p['course_title'] for p in user_progress}
            
#             for rec in recommendations:
#                 rec['enrolled'] = rec['title'] in enrolled_courses
            
#             return {
#                 "success": True,
#                 "recommendations": recommendations,
#                 "generated_at": recs[0].get("generated_at"),
#                 "count": len(recommendations)
#             }
        
#         # No recommendations found, generate new ones
#         user = users_collection.find_one({"_id": ObjectId(user_id)})
#         if user:
#             interests = user.get('interests', ["programming"])
#             recommendations = recommend_courses_by_profile(interests, top_n=10)
            
#             return {
#                 "success": True,
#                 "recommendations": recommendations,
#                 "generated_at": datetime.now(),
#                 "count": len(recommendations),
#                 "note": "Generated on the fly"
#             }
        
#         return {
#             "success": True,
#             "recommendations": [],
#             "message": "No user found"
#         }
        
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))

# @router.post("/enroll-course")
# async def enroll_course(
#     user_id: str = Form(...),
#     course_id: int = Form(...),
#     course_title: str = Form(...)
# ):
#     """Enroll user in a course"""
#     try:
#         # Check if already enrolled
#         existing = user_course_progress_collection.find_one({
#             "user_id": user_id,
#             "course_id": course_id
#         })
        
#         if existing:
#             return {
#                 "success": True,
#                 "message": "Already enrolled in this course",
#                 "progress": existing
#             }
        
#         # Create new enrollment
#         progress_doc = {
#             "user_id": user_id,
#             "course_id": course_id,
#             "course_title": course_title,
#             "progress": 0,
#             "completed": False,
#             "enrolled_at": datetime.now(),
#             "last_accessed": datetime.now(),
#             "quiz_scores": [],
#             "time_spent": 0,
#             "completed_modules": []
#         }
        
#         result = user_course_progress_collection.insert_one(progress_doc)
        
#         # Update user's completed_courses list
#         users_collection.update_one(
#             {"_id": ObjectId(user_id)},
#             {"$addToSet": {"enrolled_courses": course_title}}
#         )
        
#         return {
#             "success": True,
#             "message": "Successfully enrolled in course",
#             "progress_id": str(result.inserted_id)
#         }
        
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))

# @router.post("/update-course-progress")
# async def update_course_progress(
#     user_id: str = Form(...),
#     course_id: int = Form(...),
#     progress: float = Form(...),
#     quiz_score: float = Form(None),
#     time_spent: int = Form(0)
# ):
#     """Update user's progress in a course"""
#     try:
#         update_data = {
#             "$set": {
#                 "progress": min(100, max(0, progress)),
#                 "last_accessed": datetime.now(),
#                 "completed": progress >= 100
#             },
#             "$inc": {"time_spent": time_spent}
#         }
        
#         if quiz_score is not None:
#             update_data["$push"] = {
#                 "quiz_scores": {
#                     "score": quiz_score,
#                     "date": datetime.now()
#                 }
#             }
        
#         # Update progress
#         result = user_course_progress_collection.update_one(
#             {
#                 "user_id": user_id,
#                 "course_id": course_id
#             },
#             update_data
#         )
        
#         if result.modified_count > 0:
#             # If course completed, add to user's completed courses
#             if progress >= 100:
#                 users_collection.update_one(
#                     {"_id": ObjectId(user_id)},
#                     {
#                         "$addToSet": {"completed_courses": course_id},
#                         "$inc": {"points": 100}  # Award points for completion
#                     }
#                 )
            
#             return {
#                 "success": True,
#                 "message": "Progress updated successfully",
#                 "progress": progress
#             }
        
#         return {
#             "success": False,
#             "message": "Course progress not found"
#         }
        
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))

# @router.get("/course-progress/{user_id}")
# async def get_course_progress(user_id: str):
#     """Get all course progress for user"""
#     try:
#         progress = list(user_course_progress_collection.find({"user_id": user_id}))
        
#         # Convert ObjectId to string
#         for p in progress:
#             p["_id"] = str(p["_id"])
#             p["enrolled_at"] = p["enrolled_at"].isoformat() if isinstance(p["enrolled_at"], datetime) else p["enrolled_at"]
#             p["last_accessed"] = p["last_accessed"].isoformat() if isinstance(p["last_accessed"], datetime) else p["last_accessed"]
        
#         # Get user quiz scores for dashboard
#         quiz_scores = list(quiz_scores_collection.find({"user_id": user_id}))
#         total_quizzes = len(quiz_scores)
#         avg_score = sum(s.get("percentage", 0) for s in quiz_scores) / total_quizzes if total_quizzes > 0 else 0
        
#         return {
#             "success": True,
#             "progress": progress,
#             "stats": {
#                 "total_courses": len(progress),
#                 "completed_courses": sum(1 for p in progress if p.get("completed", False)),
#                 "total_quizzes": total_quizzes,
#                 "average_quiz_score": round(avg_score, 2),
#                 "total_learning_time": sum(p.get("time_spent", 0) for p in progress)
#             }
#         }
        
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))

# @router.get("/browse-courses")
# async def browse_courses(
#     search: str = "",
#     difficulty: str = "all",
#     min_rating: float = 0,
#     limit: int = 20
# ):
#     """Browse all available courses"""
#     try:
#         if course_data is None:
#             return {
#                 "success": True,
#                 "courses": [],
#                 "message": "Course data not loaded"
#             }
        
#         # Filter courses
#         filtered = course_data.copy()
        
#         if search:
#             search_lower = search.lower()
#             filtered = filtered[
#                 filtered['Course Name'].str.lower().str.contains(search_lower) |
#                 filtered['Course Description'].str.lower().str.contains(search_lower) |
#                 filtered['Skills'].str.lower().str.contains(search_lower)
#             ]
        
#         if difficulty != "all":
#             filtered = filtered[filtered['Difficulty Level'] == difficulty]
        
#         if min_rating > 0:
#             filtered = filtered[filtered['Course Rating'] >= min_rating]
        
#         # Convert to list
#         courses_list = []
#         for idx, row in filtered.head(limit).iterrows():
#             courses_list.append({
#                 "course_id": int(idx),
#                 "title": row['Course Name'],
#                 "university": row['University'],
#                 "difficulty": row['Difficulty Level'],
#                 "rating": float(row['Course Rating']),
#                 "url": row['Course URL'],
#                 "description": row['Course Description'][:200] + "..." if len(row['Course Description']) > 200 else row['Course Description'],
#                 "skills": row['Skills']
#             })
        
#         return {
#             "success": True,
#             "courses": courses_list,
#             "total": len(courses_list),
#             "total_available": len(course_data)
#         }
        
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))

# @router.get("/similar-courses/{course_title}")
# async def get_similar_courses(course_title: str, limit: int = 5):
#     """Get courses similar to a given course"""
#     try:
#         if course_data is None or tfidf is None:
#             return {"success": True, "courses": [], "message": "System not initialized"}
        
#         # Find the course
#         course_idx = course_data[course_data['Course Name'] == course_title].index
#         if len(course_idx) == 0:
#             return {"success": True, "courses": [], "message": "Course not found"}
        
#         course_idx = course_idx[0]
        
#         # Calculate similarity
#         similarities = cosine_similarity(tfidf_matrix[course_idx], tfidf_matrix).flatten()
        
#         # Get similar courses (excluding itself)
#         similar_indices = similarities.argsort()[-limit-1:-1][::-1]
        
#         similar_courses = []
#         for idx in similar_indices:
#             course = course_data.iloc[idx]
#             similar_courses.append({
#                 "title": course['Course Name'],
#                 "university": course['University'],
#                 "difficulty": course['Difficulty Level'],
#                 "rating": float(course['Course Rating']),
#                 "similarity": float(similarities[idx]),
#                 "url": course['Course URL']
#             })
        
#         return {
#             "success": True,
#             "original_course": course_title,
#             "similar_courses": similar_courses
#         }
        
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))

# @router.get("/all-courses")
# async def get_all_courses(limit: int = 50):
#     """Get all available courses"""
#     try:
#         if course_data is None:
#             return {"success": True, "courses": []}
        
#         courses_list = []
#         for idx, row in course_data.head(limit).iterrows():
#             courses_list.append({
#                 "course_id": int(idx),
#                 "title": row['Course Name'],
#                 "university": row['University'],
#                 "difficulty": row['Difficulty Level'],
#                 "rating": float(row['Course Rating'])
#             })
        
#         return {
#             "success": True,
#             "courses": courses_list,
#             "total": len(course_data)
#         }
        
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))

# --------------------------------------------------------------------------------------------------------------------------------------------------------------
# app/routes/courses.py - COMPLETE FILE (Integrates YOUR Streamlit model)
# from fastapi import APIRouter, HTTPException, Form
# from bson import ObjectId
# from datetime import datetime

# import pandas as pd
# from app.database import (
#     users_collection, 
#     course_recommendations_collection,
#     user_course_progress_collection,
#     quiz_scores_collection
# )
# from app.services.course_recommender import course_recommender

# router = APIRouter()

# @router.post("/generate-recommendations")
# async def generate_recommendations(user_id: str = Form(...)):
#     """Generate course recommendations for user using YOUR Streamlit model"""
#     try:
#         # Get user from database
#         user = users_collection.find_one({"_id": ObjectId(user_id)})
#         if not user:
#             raise HTTPException(status_code=404, detail="User not found")
        
#         # Get user interests and goals
#         interests = user.get('interests', [])
#         goals = user.get('learning_goals', [])
        
#         # If no interests, use default
#         if not interests:
#             interests = ["programming", "technology", "computer science"]
#             print(f"⚠️ No interests found for user {user_id}, using defaults")
        
#         # Combine interests and goals for recommendations
#         combined = interests + goals
        
#         # Generate recommendations using YOUR Streamlit model
#         recommendations = course_recommender.recommend_by_profile(combined, top_n=10)
        
#         # Check which courses user is already enrolled in
#         user_progress = list(user_course_progress_collection.find({"user_id": user_id}))
#         enrolled_courses = {p['course_title'] for p in user_progress}
        
#         # Add enrollment status to each recommendation
#         for rec in recommendations:
#             rec['enrolled'] = rec['title'] in enrolled_courses
            
#             # Add progress if enrolled
#             if rec['enrolled']:
#                 course_progress = next(
#                     (p for p in user_progress if p['course_title'] == rec['title']), 
#                     None
#                 )
#                 if course_progress:
#                     rec['progress'] = course_progress.get('progress', 0)
#                     rec['completed'] = course_progress.get('completed', False)
#                 else:
#                     rec['progress'] = 0
#                     rec['completed'] = False
        
#         # Save recommendations to database
#         recommendation_doc = {
#             "user_id": user_id,
#             "recommendations": recommendations,
#             "generated_at": datetime.now(),
#             "based_on": {
#                 "interests": interests,
#                 "goals": goals
#             }
#         }
        
#         # Insert into database
#         result = course_recommendations_collection.insert_one(recommendation_doc)
        
#         # Update user's last recommendation time
#         users_collection.update_one(
#             {"_id": ObjectId(user_id)},
#             {"$set": {"last_recommendation": datetime.now()}}
#         )
        
#         return {
#             "success": True,
#             "message": "Course recommendations generated successfully",
#             "recommendation_id": str(result.inserted_id),
#             "recommendations": recommendations,
#             "count": len(recommendations),
#             "based_on": {
#                 "interests": interests,
#                 "goals": goals
#             }
#         }
        
#     except Exception as e:
#         print(f"❌ Error generating recommendations: {e}")
#         raise HTTPException(status_code=500, detail=f"Failed to generate recommendations: {str(e)}")

# @router.get("/get-recommendations/{user_id}")
# async def get_recommendations(user_id: str):
#     """Get saved course recommendations for user"""
#     try:
#         # Get latest recommendations from database
#         recs = list(course_recommendations_collection.find(
#             {"user_id": user_id},
#             sort=[("generated_at", -1)],  # Get most recent first
#             limit=1
#         ))
        
#         if recs:
#             recommendations = recs[0].get("recommendations", [])
            
#             # Get current enrollment status
#             user_progress = list(user_course_progress_collection.find({"user_id": user_id}))
#             enrolled_courses = {p['course_title'] for p in user_progress}
            
#             # Update enrollment status for each recommendation
#             for rec in recommendations:
#                 rec['enrolled'] = rec['title'] in enrolled_courses
                
#                 # Add progress if enrolled
#                 if rec['enrolled']:
#                     course_progress = next(
#                         (p for p in user_progress if p['course_title'] == rec['title']), 
#                         None
#                     )
#                     if course_progress:
#                         rec['progress'] = course_progress.get('progress', 0)
#                         rec['completed'] = course_progress.get('completed', False)
#                     else:
#                         rec['progress'] = 0
#                         rec['completed'] = False
            
#             return {
#                 "success": True,
#                 "recommendations": recommendations,
#                 "generated_at": recs[0].get("generated_at"),
#                 "count": len(recommendations),
#                 "source": "saved_recommendations"
#             }
        
#         # No saved recommendations found - generate new ones
#         user = users_collection.find_one({"_id": ObjectId(user_id)})
#         if not user:
#             raise HTTPException(status_code=404, detail="User not found")
        
#         interests = user.get('interests', ["programming", "technology"])
#         recommendations = course_recommender.recommend_by_profile(interests, top_n=10)
        
#         # Check enrollment status
#         user_progress = list(user_course_progress_collection.find({"user_id": user_id}))
#         enrolled_courses = {p['course_title'] for p in user_progress}
        
#         for rec in recommendations:
#             rec['enrolled'] = rec['title'] in enrolled_courses
        
#         return {
#             "success": True,
#             "recommendations": recommendations,
#             "generated_at": datetime.now(),
#             "count": len(recommendations),
#             "source": "generated_on_demand"
#         }
        
#     except Exception as e:
#         print(f"❌ Error getting recommendations: {e}")
#         raise HTTPException(status_code=500, detail=f"Failed to get recommendations: {str(e)}")

# @router.post("/enroll-course")
# async def enroll_course(
#     user_id: str = Form(...),
#     course_id: int = Form(...),
#     course_title: str = Form(...)
# ):
#     """Enroll user in a course"""
#     try:
#         # Check if user exists
#         user = users_collection.find_one({"_id": ObjectId(user_id)})
#         if not user:
#             raise HTTPException(status_code=404, detail="User not found")
        
#         # Check if already enrolled
#         existing_enrollment = user_course_progress_collection.find_one({
#             "user_id": user_id,
#             "course_id": course_id
#         })
        
#         if existing_enrollment:
#             return {
#                 "success": True,
#                 "message": "Already enrolled in this course",
#                 "enrollment": {
#                     "course_id": existing_enrollment['course_id'],
#                     "course_title": existing_enrollment['course_title'],
#                     "progress": existing_enrollment.get('progress', 0),
#                     "enrolled_at": existing_enrollment['enrolled_at']
#                 }
#             }
        
#         # Create new enrollment document
#         enrollment_doc = {
#             "user_id": user_id,
#             "course_id": course_id,
#             "course_title": course_title,
#             "progress": 0,
#             "completed": False,
#             "enrolled_at": datetime.now(),
#             "last_accessed": datetime.now(),
#             "quiz_scores": [],
#             "time_spent": 0,  # in minutes
#             "completed_modules": [],
#             "notes": "",
#             "rating": None
#         }
        
#         # Insert into database
#         result = user_course_progress_collection.insert_one(enrollment_doc)
        
#         # Update user's enrolled courses list
#         users_collection.update_one(
#             {"_id": ObjectId(user_id)},
#             {"$addToSet": {"enrolled_courses": {
#                 "course_id": course_id,
#                 "course_title": course_title,
#                 "enrolled_at": datetime.now()
#             }}}
#         )
        
#         # Award points for enrolling
#         users_collection.update_one(
#             {"_id": ObjectId(user_id)},
#             {"$inc": {"points": 10}}  # 10 points for enrolling
#         )
        
#         return {
#             "success": True,
#             "message": "Successfully enrolled in course",
#             "enrollment_id": str(result.inserted_id),
#             "course": {
#                 "id": course_id,
#                 "title": course_title
#             },
#             "points_earned": 10
#         }
        
#     except Exception as e:
#         print(f"❌ Error enrolling in course: {e}")
#         raise HTTPException(status_code=500, detail=f"Failed to enroll in course: {str(e)}")

# @router.post("/update-course-progress")
# async def update_course_progress(
#     user_id: str = Form(...),
#     course_id: int = Form(...),
#     progress: float = Form(...),
#     quiz_score: float = Form(None),
#     time_spent: int = Form(0),
#     module_completed: str = Form(None)
# ):
#     """Update user's progress in a course"""
#     try:
#         # Validate progress value
#         progress = max(0, min(100, progress))
        
#         # Build update data
#         update_data = {
#             "$set": {
#                 "progress": progress,
#                 "last_accessed": datetime.now(),
#                 "completed": progress >= 100
#             },
#             "$inc": {"time_spent": time_spent}
#         }
        
#         # Add quiz score if provided
#         if quiz_score is not None:
#             update_data["$push"] = {
#                 "quiz_scores": {
#                     "score": quiz_score,
#                     "date": datetime.now(),
#                     "max_score": 100
#                 }
#             }
        
#         # Add completed module if provided
#         if module_completed:
#             update_data["$addToSet"] = {"completed_modules": module_completed}
        
#         # Update course progress
#         result = user_course_progress_collection.update_one(
#             {
#                 "user_id": user_id,
#                 "course_id": course_id
#             },
#             update_data
#         )
        
#         if result.modified_count == 0:
#             raise HTTPException(status_code=404, detail="Course enrollment not found")
        
#         # If course completed, award points and update user
#         if progress >= 100:
#             # Award points for completion
#             users_collection.update_one(
#                 {"_id": ObjectId(user_id)},
#                 {
#                     "$inc": {"points": 100},  # 100 points for completing a course
#                     "$addToSet": {"completed_courses": course_id}
#                 }
#             )
            
#             # Get course details for response
#             course_progress = user_course_progress_collection.find_one({
#                 "user_id": user_id,
#                 "course_id": course_id
#             })
            
#             return {
#                 "success": True,
#                 "message": "Congratulations! Course completed!",
#                 "progress": progress,
#                 "completed": True,
#                 "points_earned": 100,
#                 "total_time_spent": course_progress.get('time_spent', 0) if course_progress else time_spent
#             }
        
#         return {
#             "success": True,
#             "message": "Progress updated successfully",
#             "progress": progress,
#             "completed": False,
#             "points_earned": 0
#         }
        
#     except Exception as e:
#         print(f"❌ Error updating course progress: {e}")
#         raise HTTPException(status_code=500, detail=f"Failed to update progress: {str(e)}")

# @router.get("/course-progress/{user_id}")
# async def get_course_progress(user_id: str):
#     """Get all course progress for a user"""
#     try:
#         # Get user's course progress
#         progress_list = list(user_course_progress_collection.find({"user_id": user_id}))
        
#         # Format progress data
#         formatted_progress = []
#         total_time_spent = 0
#         total_quizzes = 0
#         average_quiz_score = 0
        
#         for progress in progress_list:
#             # Calculate quiz statistics
#             quiz_scores = progress.get('quiz_scores', [])
#             total_quizzes += len(quiz_scores)
#             if quiz_scores:
#                 avg_score = sum(q['score'] for q in quiz_scores) / len(quiz_scores)
#                 average_quiz_score += avg_score
            
#             # Add to total time
#             total_time_spent += progress.get('time_spent', 0)
            
#             # Format for response
#             formatted_progress.append({
#                 "course_id": progress['course_id'],
#                 "course_title": progress['course_title'],
#                 "progress": progress.get('progress', 0),
#                 "completed": progress.get('completed', False),
#                 "enrolled_at": progress['enrolled_at'].isoformat() if isinstance(progress['enrolled_at'], datetime) else progress['enrolled_at'],
#                 "last_accessed": progress['last_accessed'].isoformat() if isinstance(progress['last_accessed'], datetime) else progress['last_accessed'],
#                 "time_spent": progress.get('time_spent', 0),
#                 "quiz_count": len(quiz_scores),
#                 "average_quiz_score": sum(q['score'] for q in quiz_scores) / len(quiz_scores) if quiz_scores else 0,
#                 "completed_modules": progress.get('completed_modules', [])
#             })
        
#         # Calculate overall statistics
#         total_courses = len(progress_list)
#         completed_courses = sum(1 for p in progress_list if p.get('completed', False))
#         average_progress = sum(p.get('progress', 0) for p in progress_list) / total_courses if total_courses > 0 else 0
#         average_quiz_score = average_quiz_score / total_quizzes if total_quizzes > 0 else 0
        
#         return {
#             "success": True,
#             "progress": formatted_progress,
#             "statistics": {
#                 "total_courses": total_courses,
#                 "completed_courses": completed_courses,
#                 "in_progress_courses": total_courses - completed_courses,
#                 "average_progress": round(average_progress, 2),
#                 "total_time_spent": total_time_spent,  # minutes
#                 "total_quizzes": total_quizzes,
#                 "average_quiz_score": round(average_quiz_score, 2)
#             }
#         }
        
#     except Exception as e:
#         print(f"❌ Error getting course progress: {e}")
#         raise HTTPException(status_code=500, detail=f"Failed to get course progress: {str(e)}")

# @router.get("/browse-courses")
# async def browse_courses(
#     search: str = "",
#     difficulty: str = "all",
#     min_rating: float = 0,
#     limit: int = 20
# ):
#     """Browse and search all available courses"""
#     try:
#         # Use YOUR Streamlit model's search function
#         courses = course_recommender.search_courses(search, difficulty, min_rating, limit)
        
#         return {
#             "success": True,
#             "courses": courses,
#             "total": len(courses),
#             "total_available": len(course_recommender.data) if course_recommender.data else 0,
#             "filters": {
#                 "search": search,
#                 "difficulty": difficulty,
#                 "min_rating": min_rating
#             }
#         }
        
#     except Exception as e:
#         print(f"❌ Error browsing courses: {e}")
#         raise HTTPException(status_code=500, detail=f"Failed to browse courses: {str(e)}")

# @router.get("/similar-courses/{course_title}")
# async def get_similar_courses(course_title: str, limit: int = 5):
#     """Get courses similar to a given course"""
#     try:
#         # Use YOUR Streamlit model's similar courses function
#         similar_courses = course_recommender.recommend_similar_courses(course_title, top_n=limit)
        
#         return {
#             "success": True,
#             "original_course": course_title,
#             "similar_courses": similar_courses,
#             "count": len(similar_courses)
#         }
        
#     except Exception as e:
#         print(f"❌ Error getting similar courses: {e}")
#         raise HTTPException(status_code=500, detail=f"Failed to get similar courses: {str(e)}")

# @router.get("/all-courses")
# async def get_all_courses(limit: int = 50):
#     """Get all available courses"""
#     try:
#         if not course_recommender.initialized or course_recommender.data is None:
#             return {
#                 "success": True,
#                 "courses": [],
#                 "message": "Course data not loaded"
#             }
        
#         courses_list = []
#         for idx, row in course_recommender.data.head(limit).iterrows():
#             courses_list.append({
#                 "course_id": int(idx),
#                 "title": row['Course Name'],
#                 "university": row['University'],
#                 "difficulty": row['Difficulty Level'],
#                 "rating": float(row['Course Rating']),
#                 "url": row['Course URL']
#             })
        
#         return {
#             "success": True,
#             "courses": courses_list,
#             "total": len(course_recommender.data),
#             "returned": len(courses_list)
#         }
        
#     except Exception as e:
#         print(f"❌ Error getting all courses: {e}")
#         raise HTTPException(status_code=500, detail=f"Failed to get courses: {str(e)}")

# @router.get("/course/{course_id}")
# async def get_course_details(course_id: int):
#     """Get details of a specific course"""
#     try:
#         if not course_recommender.initialized or course_recommender.data is None:
#             raise HTTPException(status_code=404, detail="Course data not loaded")
        
#         if course_id < 0 or course_id >= len(course_recommender.data):
#             raise HTTPException(status_code=404, detail="Course not found")
        
#         course = course_recommender.data.iloc[course_id]
        
#         return {
#             "success": True,
#             "course": {
#                 "course_id": course_id,
#                 "title": course['Course Name'],
#                 "university": course['University'],
#                 "difficulty": course['Difficulty Level'],
#                 "rating": float(course['Course Rating']) if pd.notna(course['Course Rating']) else 0.0,
#                 "url": course['Course URL'],
#                 "description": course['Course Description'],
#                 "skills": course['Skills'] if pd.notna(course['Skills']) else "",
#                 "full_description": course['Course Description']
#             }
#         }
        
#     except Exception as e:
#         print(f"❌ Error getting course details: {e}")
#         raise HTTPException(status_code=500, detail=f"Failed to get course details: {str(e)}")

# @router.post("/save-course-note")
# async def save_course_note(
#     user_id: str = Form(...),
#     course_id: int = Form(...),
#     note: str = Form(...)
# ):
#     """Save a note for a course"""
#     try:
#         result = user_course_progress_collection.update_one(
#             {
#                 "user_id": user_id,
#                 "course_id": course_id
#             },
#             {
#                 "$set": {
#                     "notes": note,
#                     "last_accessed": datetime.now()
#                 }
#             }
#         )
        
#         if result.modified_count == 0:
#             raise HTTPException(status_code=404, detail="Course enrollment not found")
        
#         return {
#             "success": True,
#             "message": "Note saved successfully"
#         }
        
#     except Exception as e:
#         print(f"❌ Error saving course note: {e}")
#         raise HTTPException(status_code=500, detail=f"Failed to save note: {str(e)}")

# @router.post("/rate-course")
# async def rate_course(
#     user_id: str = Form(...),
#     course_id: int = Form(...),
#     rating: float = Form(...)
# ):
#     """Rate a completed course"""
#     try:
#         # Validate rating
#         rating = max(1, min(5, rating))
        
#         # Check if course is completed
#         course_progress = user_course_progress_collection.find_one({
#             "user_id": user_id,
#             "course_id": course_id,
#             "completed": True
#         })
        
#         if not course_progress:
#             raise HTTPException(status_code=400, detail="Course must be completed before rating")
        
#         # Update rating
#         result = user_course_progress_collection.update_one(
#             {
#                 "user_id": user_id,
#                 "course_id": course_id
#             },
#             {
#                 "$set": {
#                     "rating": rating,
#                     "rated_at": datetime.now()
#                 }
#             }
#         )
        
#         if result.modified_count == 0:
#             raise HTTPException(status_code=404, detail="Course enrollment not found")
        
#         # Award points for rating
#         users_collection.update_one(
#             {"_id": ObjectId(user_id)},
#             {"$inc": {"points": 5}}  # 5 points for rating
#         )
        
#         return {
#             "success": True,
#             "message": "Course rated successfully",
#             "rating": rating,
#             "points_earned": 5
#         }
        
#     except Exception as e:
#         print(f"❌ Error rating course: {e}")
#         raise HTTPException(status_code=500, detail=f"Failed to rate course: {str(e)}")

# @router.get("/user-courses/{user_id}")
# async def get_user_courses(user_id: str):
#     """Get all courses user is enrolled in"""
#     try:
#         # Get enrolled courses
#         enrolled_courses = list(user_course_progress_collection.find({"user_id": user_id}))
        
#         # Get recommended courses
#         recommendations_data = await get_recommendations(user_id)
#         recommended_courses = recommendations_data.get("recommendations", [])[:5]
        
#         # Get user info
#         user = users_collection.find_one({"_id": ObjectId(user_id)})
        
#         return {
#             "success": True,
#             "enrolled_courses": [
#                 {
#                     "course_id": course['course_id'],
#                     "title": course['course_title'],
#                     "progress": course.get('progress', 0),
#                     "completed": course.get('completed', False),
#                     "enrolled_at": course['enrolled_at'].isoformat() if isinstance(course['enrolled_at'], datetime) else course['enrolled_at']
#                 }
#                 for course in enrolled_courses
#             ],
#             "recommended_courses": recommended_courses,
#             "user_interests": user.get('interests', []) if user else [],
#             "total_enrolled": len(enrolled_courses),
#             "total_completed": sum(1 for c in enrolled_courses if c.get('completed', False))
#         }
        
#     except Exception as e:
#         print(f"❌ Error getting user courses: {e}")
#         raise HTTPException(status_code=500, detail=f"Failed to get user courses: {str(e)}")

# @router.get("/course-stats/{user_id}")
# async def get_course_stats(user_id: str):
#     """Get detailed course statistics for user"""
#     try:
#         # Get course progress
#         progress_data = await get_course_progress(user_id)
        
#         # Get quiz scores
#         quiz_scores = list(quiz_scores_collection.find({"user_id": user_id}))
        
#         # Calculate statistics
#         total_quizzes = len(quiz_scores)
#         quiz_scores_list = [s.get("percentage", 0) for s in quiz_scores]
#         average_quiz_score = sum(quiz_scores_list) / total_quizzes if total_quizzes > 0 else 0
        
#         # Get learning time distribution
#         today = datetime.now().date()
#         week_ago = datetime.now().timestamp() - (7 * 24 * 60 * 60)
        
#         recent_quizzes = [s for s in quiz_scores if s.get("submitted_at", datetime.now()).timestamp() > week_ago]
#         quizzes_this_week = len(recent_quizzes)
        
#         # Get user points
#         user = users_collection.find_one({"_id": ObjectId(user_id)})
#         user_points = user.get("points", 0) if user else 0
        
#         return {
#             "success": True,
#             "statistics": {
#                 **progress_data.get("statistics", {}),
#                 "quiz_performance": {
#                     "total_quizzes": total_quizzes,
#                     "average_score": round(average_quiz_score, 2),
#                     "best_score": max(quiz_scores_list) if quiz_scores_list else 0,
#                     "worst_score": min(quiz_scores_list) if quiz_scores_list else 0,
#                     "quizzes_this_week": quizzes_this_week
#                 },
#                 "learning_consistency": {
#                     "streak_days": user.get("streak_days", 0) if user else 0,
#                     "total_points": user_points,
#                     "level": "Beginner" if user_points < 100 else "Intermediate" if user_points < 500 else "Advanced"
#                 }
#             }
#         }
        
#     except Exception as e:
#         print(f"❌ Error getting course stats: {e}")
#         raise HTTPException(status_code=500, detail=f"Failed to get course statistics: {str(e)}")


# ---------------------------------------latest working------------


# from fastapi import APIRouter, HTTPException, Form
# from bson import ObjectId
# from datetime import datetime
# import pandas as pd
# from app.database import (
#     users_collection, 
#     course_recommendations_collection,
#     user_course_progress_collection,
#     quiz_scores_collection
# )
# from app.services.course_recommender import course_recommender
# import random

# router = APIRouter()

# @router.post("/generate-recommendations")
# async def generate_recommendations(user_id: str = Form(...)):
#     """Generate course recommendations for user using YOUR Streamlit model"""
#     try:
#         # Get user from database
#         user = users_collection.find_one({"_id": ObjectId(user_id)})
#         if not user:
#             raise HTTPException(status_code=404, detail="User not found")
        
#         # Get user interests and goals
#         interests = user.get('interests', [])
#         goals = user.get('learning_goals', [])
        
#         # If no interests, use default
#         if not interests:
#             interests = ["programming", "technology", "computer science"]
#             print(f"⚠️ No interests found for user {user_id}, using defaults")
        
#         # Combine interests and goals for recommendations
#         combined = interests + goals
        
#         # Generate recommendations using YOUR Streamlit model
#         recommendations = course_recommender.recommend_by_profile(combined, top_n=15)
        
#         # Get user's enrolled courses
#         user_progress = list(user_course_progress_collection.find({"user_id": user_id}))
#         enrolled_courses = {p['course_title'] for p in user_progress}
        
#         # Add enrollment status and progress to each recommendation
#         for rec in recommendations:
#             rec['enrolled'] = rec['title'] in enrolled_courses
            
#             # Add progress if enrolled
#             if rec['enrolled']:
#                 course_progress = next(
#                     (p for p in user_progress if p['course_title'] == rec['title']), 
#                     None
#                 )
#                 if course_progress:
#                     rec['progress'] = course_progress.get('progress', 0)
#                     rec['completed'] = course_progress.get('completed', False)
#                 else:
#                     rec['progress'] = 0
#                     rec['completed'] = False
        
#         # Save recommendations to database
#         recommendation_doc = {
#             "user_id": user_id,
#             "recommendations": recommendations,
#             "generated_at": datetime.now(),
#             "based_on": {
#                 "interests": interests,
#                 "goals": goals
#             }
#         }
        
#         # Insert into database
#         result = course_recommendations_collection.insert_one(recommendation_doc)
        
#         # Update user's last recommendation time
#         users_collection.update_one(
#             {"_id": ObjectId(user_id)},
#             {"$set": {"last_recommendation": datetime.now()}}
#         )
        
#         return {
#             "success": True,
#             "message": "Course recommendations generated successfully",
#             "recommendation_id": str(result.inserted_id),
#             "recommendations": recommendations,
#             "count": len(recommendations),
#             "based_on": {
#                 "interests": interests,
#                 "goals": goals
#             }
#         }
        
#     except Exception as e:
#         print(f"❌ Error generating recommendations: {e}")
#         raise HTTPException(status_code=500, detail=f"Failed to generate recommendations: {str(e)}")

# @router.get("/get-recommendations/{user_id}")
# async def get_recommendations(user_id: str):
#     """Get saved course recommendations for user (FILTERS OUT ENROLLED COURSES)"""
#     try:
#         # Get user's enrolled courses
#         user_progress = list(user_course_progress_collection.find({"user_id": user_id}))
#         enrolled_course_titles = {p['course_title'] for p in user_progress}
        
#         # Get latest recommendations from database
#         recs = list(course_recommendations_collection.find(
#             {"user_id": user_id},
#             sort=[("generated_at", -1)],  # Get most recent first
#             limit=1
#         ))
        
#         if recs:
#             recommendations = recs[0].get("recommendations", [])
            
#             # FILTER OUT ENROLLED COURSES
#             filtered_recommendations = []
#             for rec in recommendations:
#                 if rec.get('title') not in enrolled_course_titles:
#                     # Add enrolled status (should be False)
#                     rec['enrolled'] = False
#                     # Ensure all required fields exist
#                     rec['course_id'] = rec.get('course_id', random.randint(1000, 9999))
#                     rec['university'] = rec.get('university', 'Unknown University')
#                     rec['difficulty'] = rec.get('difficulty', 'Beginner')
#                     rec['rating'] = rec.get('rating', 4.0)
#                     rec['url'] = rec.get('url', '#')
#                     rec['description'] = rec.get('description', 'No description available.')
#                     rec['skills'] = rec.get('skills', '')
#                     rec['match_score'] = rec.get('match_score', 0.5)
#                     filtered_recommendations.append(rec)
            
#             return {
#                 "success": True,
#                 "recommendations": filtered_recommendations,
#                 "generated_at": recs[0].get("generated_at"),
#                 "count": len(filtered_recommendations),
#                 "source": "saved_recommendations",
#                 "filtered_out": len(recommendations) - len(filtered_recommendations)
#             }
        
#         # No saved recommendations found - generate new ones
#         user = users_collection.find_one({"_id": ObjectId(user_id)})
#         if not user:
#             raise HTTPException(status_code=404, detail="User not found")
        
#         interests = user.get('interests', ["programming", "technology"])
#         recommendations = course_recommender.recommend_by_profile(interests, top_n=15)
        
#         # Filter out enrolled courses
#         filtered_recommendations = []
#         for rec in recommendations:
#             if rec.get('title') not in enrolled_course_titles:
#                 rec['enrolled'] = False
#                 rec['course_id'] = rec.get('course_id', random.randint(1000, 9999))
#                 rec['university'] = rec.get('university', 'Unknown University')
#                 rec['difficulty'] = rec.get('difficulty', 'Beginner')
#                 rec['rating'] = rec.get('rating', 4.0)
#                 rec['url'] = rec.get('url', '#')
#                 rec['description'] = rec.get('description', 'No description available.')
#                 rec['skills'] = rec.get('skills', '')
#                 rec['match_score'] = rec.get('match_score', 0.5)
#                 filtered_recommendations.append(rec)
        
#         return {
#             "success": True,
#             "recommendations": filtered_recommendations,
#             "generated_at": datetime.now(),
#             "count": len(filtered_recommendations),
#             "source": "generated_on_demand",
#             "filtered_out": len(recommendations) - len(filtered_recommendations)
#         }
        
#     except Exception as e:
#         print(f"❌ Error getting recommendations: {e}")
#         # Return sample data if error
#         sample_recommendations = [
#             {
#                 "course_id": 1,
#                 "title": "Introduction to Python Programming",
#                 "university": "University of Michigan",
#                 "difficulty": "Beginner",
#                 "rating": 4.8,
#                 "match_score": 0.95,
#                 "description": "Learn Python programming fundamentals for beginners.",
#                 "skills": "Python, Programming, Computer Science",
#                 "url": "#",
#                 "enrolled": False
#             },
#             {
#                 "course_id": 2,
#                 "title": "Machine Learning Fundamentals",
#                 "university": "Stanford University",
#                 "difficulty": "Intermediate",
#                 "rating": 4.7,
#                 "match_score": 0.88,
#                 "description": "Introduction to machine learning concepts and algorithms.",
#                 "skills": "Machine Learning, Python, Statistics",
#                 "url": "#",
#                 "enrolled": False
#             }
#         ]
        
#         return {
#             "success": True,
#             "recommendations": sample_recommendations,
#             "generated_at": datetime.now(),
#             "count": len(sample_recommendations),
#             "source": "sample_data",
#             "error": str(e)
#         }

# @router.post("/enroll-course")
# async def enroll_course(
#     user_id: str = Form(...),
#     course_id: int = Form(...),
#     course_title: str = Form(...)
# ):
#     """Enroll user in a course"""
#     try:
#         # Check if user exists
#         user = users_collection.find_one({"_id": ObjectId(user_id)})
#         if not user:
#             raise HTTPException(status_code=404, detail="User not found")
        
#         # Check if already enrolled
#         existing_enrollment = user_course_progress_collection.find_one({
#             "user_id": user_id,
#             "course_id": course_id
#         })
        
#         if existing_enrollment:
#             return {
#                 "success": True,
#                 "message": "Already enrolled in this course",
#                 "enrollment": {
#                     "course_id": existing_enrollment['course_id'],
#                     "course_title": existing_enrollment['course_title'],
#                     "progress": existing_enrollment.get('progress', 0),
#                     "enrolled_at": existing_enrollment['enrolled_at']
#                 }
#             }
        
#         # Create new enrollment document
#         enrollment_doc = {
#             "user_id": user_id,
#             "course_id": course_id,
#             "course_title": course_title,
#             "progress": 0,
#             "completed": False,
#             "enrolled_at": datetime.now(),
#             "last_accessed": datetime.now(),
#             "quiz_scores": [],
#             "time_spent": 0,  # in minutes
#             "completed_modules": [],
#             "notes": "",
#             "rating": None
#         }
        
#         # Insert into database
#         result = user_course_progress_collection.insert_one(enrollment_doc)
        
#         # Update user's enrolled courses list
#         users_collection.update_one(
#             {"_id": ObjectId(user_id)},
#             {"$addToSet": {"enrolled_courses": {
#                 "course_id": course_id,
#                 "course_title": course_title,
#                 "enrolled_at": datetime.now()
#             }}}
#         )
        
#         # Award points for enrolling
#         users_collection.update_one(
#             {"_id": ObjectId(user_id)},
#             {"$inc": {"points": 10}}  # 10 points for enrolling
#         )
        
#         return {
#             "success": True,
#             "message": "Successfully enrolled in course",
#             "enrollment_id": str(result.inserted_id),
#             "course": {
#                 "id": course_id,
#                 "title": course_title
#             },
#             "points_earned": 10
#         }
        
#     except Exception as e:
#         print(f"❌ Error enrolling in course: {e}")
#         raise HTTPException(status_code=500, detail=f"Failed to enroll in course: {str(e)}")

# @router.post("/update-course-progress")
# async def update_course_progress(
#     user_id: str = Form(...),
#     course_id: int = Form(...),
#     progress: float = Form(...),
#     quiz_score: float = Form(None),
#     time_spent: int = Form(0),
#     module_completed: str = Form(None)
# ):
#     """Update user's progress in a course"""
#     try:
#         # Validate progress value
#         progress = max(0, min(100, progress))
        
#         # Build update data
#         update_data = {
#             "$set": {
#                 "progress": progress,
#                 "last_accessed": datetime.now(),
#                 "completed": progress >= 100
#             },
#             "$inc": {"time_spent": time_spent}
#         }
        
#         # Add quiz score if provided
#         if quiz_score is not None:
#             update_data["$push"] = {
#                 "quiz_scores": {
#                     "score": quiz_score,
#                     "date": datetime.now(),
#                     "max_score": 100
#                 }
#             }
        
#         # Add completed module if provided
#         if module_completed:
#             update_data["$addToSet"] = {"completed_modules": module_completed}
        
#         # Update course progress
#         result = user_course_progress_collection.update_one(
#             {
#                 "user_id": user_id,
#                 "course_id": course_id
#             },
#             update_data
#         )
        
#         if result.modified_count == 0:
#             raise HTTPException(status_code=404, detail="Course enrollment not found")
        
#         # If course completed, award points and update user
#         if progress >= 100:
#             # Award points for completion
#             users_collection.update_one(
#                 {"_id": ObjectId(user_id)},
#                 {
#                     "$inc": {"points": 100},  # 100 points for completing a course
#                     "$addToSet": {"completed_courses": course_id}
#                 }
#             )
            
#             # Get course details for response
#             course_progress = user_course_progress_collection.find_one({
#                 "user_id": user_id,
#                 "course_id": course_id
#             })
            
#             return {
#                 "success": True,
#                 "message": "Congratulations! Course completed!",
#                 "progress": progress,
#                 "completed": True,
#                 "points_earned": 100,
#                 "total_time_spent": course_progress.get('time_spent', 0) if course_progress else time_spent
#             }
        
#         return {
#             "success": True,
#             "message": "Progress updated successfully",
#             "progress": progress,
#             "completed": False,
#             "points_earned": 0
#         }
        
#     except Exception as e:
#         print(f"❌ Error updating course progress: {e}")
#         raise HTTPException(status_code=500, detail=f"Failed to update progress: {str(e)}")

# @router.get("/course-progress/{user_id}")
# async def get_course_progress(user_id: str):
#     """Get all course progress for a user"""
#     try:
#         # Get user's course progress
#         progress_list = list(user_course_progress_collection.find({"user_id": user_id}))
        
#         # Format progress data
#         formatted_progress = []
#         total_time_spent = 0
#         total_quizzes = 0
#         average_quiz_score = 0
        
#         for progress in progress_list:
#             # Calculate quiz statistics
#             quiz_scores = progress.get('quiz_scores', [])
#             total_quizzes += len(quiz_scores)
#             if quiz_scores:
#                 avg_score = sum(q['score'] for q in quiz_scores) / len(quiz_scores)
#                 average_quiz_score += avg_score
            
#             # Add to total time
#             total_time_spent += progress.get('time_spent', 0)
            
#             # Format for response
#             formatted_progress.append({
#                 "course_id": progress['course_id'],
#                 "course_title": progress['course_title'],
#                 "progress": progress.get('progress', 0),
#                 "completed": progress.get('completed', False),
#                 "enrolled_at": progress['enrolled_at'].isoformat() if isinstance(progress['enrolled_at'], datetime) else progress['enrolled_at'],
#                 "last_accessed": progress['last_accessed'].isoformat() if isinstance(progress['last_accessed'], datetime) else progress['last_accessed'],
#                 "time_spent": progress.get('time_spent', 0),
#                 "quiz_count": len(quiz_scores),
#                 "average_quiz_score": sum(q['score'] for q in quiz_scores) / len(quiz_scores) if quiz_scores else 0,
#                 "completed_modules": progress.get('completed_modules', [])
#             })
        
#         # Calculate overall statistics
#         total_courses = len(progress_list)
#         completed_courses = sum(1 for p in progress_list if p.get('completed', False))
#         average_progress = sum(p.get('progress', 0) for p in progress_list) / total_courses if total_courses > 0 else 0
#         average_quiz_score = average_quiz_score / total_quizzes if total_quizzes > 0 else 0
        
#         return {
#             "success": True,
#             "progress": formatted_progress,
#             "statistics": {
#                 "total_courses": total_courses,
#                 "completed_courses": completed_courses,
#                 "in_progress_courses": total_courses - completed_courses,
#                 "average_progress": round(average_progress, 2),
#                 "total_time_spent": total_time_spent,  # minutes
#                 "total_quizzes": total_quizzes,
#                 "average_quiz_score": round(average_quiz_score, 2)
#             }
#         }
        
#     except Exception as e:
#         print(f"❌ Error getting course progress: {e}")
#         raise HTTPException(status_code=500, detail=f"Failed to get course progress: {str(e)}")

# @router.get("/browse-courses")
# async def browse_courses(
#     search: str = "",
#     difficulty: str = "all",
#     min_rating: float = 0,
#     limit: int = 20
# ):
#     """Browse and search all available courses"""
#     try:
#         # Use YOUR Streamlit model's search function
#         courses = course_recommender.search_courses(search, difficulty, min_rating, limit)
        
#         return {
#             "success": True,
#             "courses": courses,
#             "total": len(courses),
#             "total_available": len(course_recommender.data) if course_recommender.data else 0,
#             "filters": {
#                 "search": search,
#                 "difficulty": difficulty,
#                 "min_rating": min_rating
#             }
#         }
        
#     except Exception as e:
#         print(f"❌ Error browsing courses: {e}")
#         raise HTTPException(status_code=500, detail=f"Failed to browse courses: {str(e)}")

# @router.get("/similar-courses/{course_title}")
# async def get_similar_courses(course_title: str, limit: int = 5):
#     """Get courses similar to a given course"""
#     try:
#         # Use YOUR Streamlit model's similar courses function
#         similar_courses = course_recommender.recommend_similar_courses(course_title, top_n=limit)
        
#         # Format the response
#         formatted_courses = []
#         for i, course in enumerate(similar_courses):
#             formatted_courses.append({
#                 "course_id": i + 1000,  # Generate unique ID
#                 "title": course.get('title', f"Similar Course {i+1}"),
#                 "university": course.get('university', 'Various Universities'),
#                 "difficulty": course.get('difficulty', 'Intermediate'),
#                 "rating": float(course.get('rating', 4.0)),
#                 "url": course.get('url', '#'),
#                 "description": course.get('description', f'Course similar to {course_title}'),
#                 "skills": course.get('skills', ''),
#                 "similarity": course.get('similarity', 0.7),
#                 "match_score": course.get('similarity', 0.7) or 0.7
#             })
        
#         return {
#             "success": True,
#             "original_course": course_title,
#             "similar_courses": formatted_courses,
#             "count": len(formatted_courses)
#         }
        
#     except Exception as e:
#         print(f"❌ Error getting similar courses: {e}")
#         # Return sample similar courses if error
#         sample_courses = [
#             {
#                 "course_id": 101,
#                 "title": f"Advanced {course_title}",
#                 "university": "University of Technology",
#                 "difficulty": "Advanced",
#                 "rating": 4.5,
#                 "url": "#",
#                 "description": f"Advanced concepts and applications of {course_title}",
#                 "skills": f"{course_title}, Advanced Topics",
#                 "similarity": 0.85,
#                 "match_score": 0.85
#             },
#             {
#                 "course_id": 102,
#                 "title": f"{course_title} Fundamentals",
#                 "university": "Learning University",
#                 "difficulty": "Beginner",
#                 "rating": 4.2,
#                 "url": "#",
#                 "description": f"Basic concepts and introduction to {course_title}",
#                 "skills": f"{course_title}, Fundamentals",
#                 "similarity": 0.75,
#                 "match_score": 0.75
#             }
#         ]
        
#         return {
#             "success": True,
#             "original_course": course_title,
#             "similar_courses": sample_courses,
#             "count": len(sample_courses),
#             "note": "Sample data returned due to error"
#         }

# @router.get("/all-courses")
# async def get_all_courses(limit: int = 50):
#     """Get all available courses"""
#     try:
#         if not course_recommender.initialized or course_recommender.data is None:
#             return {
#                 "success": True,
#                 "courses": [],
#                 "message": "Course data not loaded"
#             }
        
#         courses_list = []
#         for idx, row in course_recommender.data.head(limit).iterrows():
#             courses_list.append({
#                 "course_id": int(idx),
#                 "title": row['Course Name'],
#                 "university": row['University'],
#                 "difficulty": row['Difficulty Level'],
#                 "rating": float(row['Course Rating']),
#                 "url": row['Course URL']
#             })
        
#         return {
#             "success": True,
#             "courses": courses_list,
#             "total": len(course_recommender.data),
#             "returned": len(courses_list)
#         }
        
#     except Exception as e:
#         print(f"❌ Error getting all courses: {e}")
#         raise HTTPException(status_code=500, detail=f"Failed to get courses: {str(e)}")

# @router.get("/course/{course_id}")
# async def get_course_details(course_id: int):
#     """Get details of a specific course"""
#     try:
#         if not course_recommender.initialized or course_recommender.data is None:
#             raise HTTPException(status_code=404, detail="Course data not loaded")
        
#         if course_id < 0 or course_id >= len(course_recommender.data):
#             raise HTTPException(status_code=404, detail="Course not found")
        
#         course = course_recommender.data.iloc[course_id]
        
#         return {
#             "success": True,
#             "course": {
#                 "course_id": course_id,
#                 "title": course['Course Name'],
#                 "university": course['University'],
#                 "difficulty": course['Difficulty Level'],
#                 "rating": float(course['Course Rating']) if pd.notna(course['Course Rating']) else 0.0,
#                 "url": course['Course URL'],
#                 "description": course['Course Description'],
#                 "skills": course['Skills'] if pd.notna(course['Skills']) else "",
#                 "full_description": course['Course Description']
#             }
#         }
        
#     except Exception as e:
#         print(f"❌ Error getting course details: {e}")
#         raise HTTPException(status_code=500, detail=f"Failed to get course details: {str(e)}")

# @router.post("/save-course-note")
# async def save_course_note(
#     user_id: str = Form(...),
#     course_id: int = Form(...),
#     note: str = Form(...)
# ):
#     """Save a note for a course"""
#     try:
#         result = user_course_progress_collection.update_one(
#             {
#                 "user_id": user_id,
#                 "course_id": course_id
#             },
#             {
#                 "$set": {
#                     "notes": note,
#                     "last_accessed": datetime.now()
#                 }
#             }
#         )
        
#         if result.modified_count == 0:
#             raise HTTPException(status_code=404, detail="Course enrollment not found")
        
#         return {
#             "success": True,
#             "message": "Note saved successfully"
#         }
        
#     except Exception as e:
#         print(f"❌ Error saving course note: {e}")
#         raise HTTPException(status_code=500, detail=f"Failed to save note: {str(e)}")

# @router.post("/rate-course")
# async def rate_course(
#     user_id: str = Form(...),
#     course_id: int = Form(...),
#     rating: float = Form(...)
# ):
#     """Rate a completed course"""
#     try:
#         # Validate rating
#         rating = max(1, min(5, rating))
        
#         # Check if course is completed
#         course_progress = user_course_progress_collection.find_one({
#             "user_id": user_id,
#             "course_id": course_id,
#             "completed": True
#         })
        
#         if not course_progress:
#             raise HTTPException(status_code=400, detail="Course must be completed before rating")
        
#         # Update rating
#         result = user_course_progress_collection.update_one(
#             {
#                 "user_id": user_id,
#                 "course_id": course_id
#             },
#             {
#                 "$set": {
#                     "rating": rating,
#                     "rated_at": datetime.now()
#                 }
#             }
#         )
        
#         if result.modified_count == 0:
#             raise HTTPException(status_code=404, detail="Course enrollment not found")
        
#         # Award points for rating
#         users_collection.update_one(
#             {"_id": ObjectId(user_id)},
#             {"$inc": {"points": 5}}  # 5 points for rating
#         )
        
#         return {
#             "success": True,
#             "message": "Course rated successfully",
#             "rating": rating,
#             "points_earned": 5
#         }
        
#     except Exception as e:
#         print(f"❌ Error rating course: {e}")
#         raise HTTPException(status_code=500, detail=f"Failed to rate course: {str(e)}")

# @router.get("/user-courses/{user_id}")
# async def get_user_courses(user_id: str):
#     """Get all courses user is enrolled in"""
#     try:
#         # Get enrolled courses
#         enrolled_courses = list(user_course_progress_collection.find({"user_id": user_id}))
        
#         # Format enrolled courses
#         formatted_enrolled = []
#         for course in enrolled_courses:
#             formatted_enrolled.append({
#                 "course_id": course.get('course_id'),
#                 "title": course.get('course_title'),
#                 "progress": course.get('progress', 0),
#                 "completed": course.get('completed', False),
#                 "enrolled_at": course.get('enrolled_at').isoformat() if isinstance(course.get('enrolled_at'), datetime) else course.get('enrolled_at'),
#                 "university": "Various Universities",
#                 "rating": course.get('rating')
#             })
        
#         # Get user info
#         user = users_collection.find_one({"_id": ObjectId(user_id)})
        
#         return {
#             "success": True,
#             "enrolled_courses": formatted_enrolled,
#             "user_interests": user.get('interests', []) if user else [],
#             "total_enrolled": len(enrolled_courses),
#             "total_completed": sum(1 for c in enrolled_courses if c.get('completed', False))
#         }
        
#     except Exception as e:
#         print(f"❌ Error getting user courses: {e}")
#         # Return empty data if error
#         return {
#             "success": True,
#             "enrolled_courses": [],
#             "user_interests": [],
#             "total_enrolled": 0,
#             "total_completed": 0
#         }

# @router.get("/course-stats/{user_id}")
# async def get_course_stats(user_id: str):
#     """Get detailed course statistics for user"""
#     try:
#         # Get course progress
#         progress_data = await get_course_progress(user_id)
        
#         # Get quiz scores
#         quiz_scores = list(quiz_scores_collection.find({"user_id": user_id}))
        
#         # Calculate statistics
#         total_quizzes = len(quiz_scores)
#         quiz_scores_list = [s.get("percentage", 0) for s in quiz_scores]
#         average_quiz_score = sum(quiz_scores_list) / total_quizzes if total_quizzes > 0 else 0
        
#         # Get user info
#         user = users_collection.find_one({"_id": ObjectId(user_id)})
#         user_points = user.get("points", 0) if user else 0
        
#         # Get learning time distribution
#         total_learning_time = progress_data.get("statistics", {}).get("total_time_spent", 0)
        
#         return {
#             "success": True,
#             "statistics": {
#                 **progress_data.get("statistics", {}),
#                 "quiz_performance": {
#                     "total_quizzes": total_quizzes,
#                     "average_score": round(average_quiz_score, 2),
#                     "best_score": max(quiz_scores_list) if quiz_scores_list else 0,
#                     "worst_score": min(quiz_scores_list) if quiz_scores_list else 0,
#                 },
#                 "learning_consistency": {
#                     "streak_days": user.get("streak_days", 0) if user else 0,
#                     "total_points": user_points,
#                     "level": "Beginner" if user_points < 100 else "Intermediate" if user_points < 500 else "Advanced"
#                 }
#             }
#         }
        
#     except Exception as e:
#         print(f"❌ Error getting course stats: {e}")
#         raise HTTPException(status_code=500, detail=f"Failed to get course statistics: {str(e)}")


from fastapi import APIRouter, HTTPException, Form
from bson import ObjectId
from datetime import datetime
import pandas as pd
from app.database import (
    users_collection, 
    course_recommendations_collection,
    user_course_progress_collection,
    quiz_scores_collection,
    documents_collection,
    outputs_collection
)
from app.services.course_recommender import course_recommender
import random

router = APIRouter()

@router.get("/categorized-courses")
async def get_categorized_courses():
    """Get all courses organized by categories"""
    try:
        if not course_recommender.initialized or course_recommender.data is None:
            return {
                "success": True,
                "categories": {},
                "message": "Course data not loaded"
            }
        
        categories = {
            "Web Development": [],
            "Programming": [],
            "Data Science": [],
            "Business": [],
            "Design": [],
            "Health": [],
            "Psychology": [],
            "Mathematics": [],
            "Science": [],
            "Engineering": [],
            "Art & Humanities": [],
            "Other": []
        }
        
        # Create a priority-based mapping
        category_mapping = [
            {
                "name": "Web Development",
                "keywords": ['web', 'html', 'css', 'javascript', 'frontend', 'backend', 'full stack', 
                           'react', 'angular', 'vue', 'node', 'express', 'django', 'flask', 
                           'responsive', 'api', 'rest', 'graphql', 'websocket', 'bootstrap', 'tailwind'],
                "priority": 1
            },
            {
                "name": "Programming",
                "keywords": ['python', 'java', 'javascript', 'programming', 'coding', 'software', 
                           'c++', 'c#', 'ruby', 'go', 'rust', 'swift', 'kotlin', 'typescript',
                           'algorithm', 'data structure', 'object-oriented', 'functional programming'],
                "priority": 2
            },
            {
                "name": "Data Science",
                "keywords": ['data', 'machine learning', 'ai', 'artificial intelligence', 'analytics', 
                           'statistics', 'data science', 'deep learning', 'neural network', 'tensorflow',
                           'pytorch', 'scikit-learn', 'pandas', 'numpy', 'big data', 'data mining',
                           'data visualization', 'tableau', 'power bi'],
                "priority": 3
            },
            {
                "name": "Business",
                "keywords": ['business', 'management', 'marketing', 'finance', 'entrepreneurship', 
                           'leadership', 'strategy', 'economics', 'accounting', 'project management',
                           'supply chain', 'operations', 'hr', 'human resources', 'sales', 'negotiation'],
                "priority": 4
            },
            {
                "name": "Design",
                "keywords": ['design', 'ui', 'ux', 'user interface', 'user experience', 'graphic', 
                           'creative', 'photoshop', 'illustrator', 'figma', 'adobe', 'sketch',
                           'interaction design', 'visual design', 'typography', 'color theory'],
                "priority": 5
            },
            {
                "name": "Health",
                "keywords": ['health', 'medical', 'biology', 'nutrition', 'fitness', 'medicine', 
                           'anatomy', 'physiology', 'public health', 'nursing', 'pharmacy',
                           'mental health', 'wellness', 'exercise', 'diet', 'healthcare'],
                "priority": 6
            },
            {
                "name": "Psychology",
                "keywords": ['psychology', 'mental', 'behavior', 'social', 'cognitive', 'therapy', 
                           'counseling', 'psychiatry', 'neuroscience', 'developmental', 'clinical',
                           'abnormal psychology', 'personality', 'psychotherapy', 'behavioral'],
                "priority": 7
            },
            {
                "name": "Mathematics",
                "keywords": ['math', 'mathematics', 'calculus', 'algebra', 'statistics', 'geometry', 
                           'trigonometry', 'linear algebra', 'probability', 'discrete math',
                           'number theory', 'differential equations', 'mathematical modeling'],
                "priority": 8
            },
            {
                "name": "Science",
                "keywords": ['science', 'physics', 'chemistry', 'biology', 'astronomy', 'geology',
                           'environmental', 'earth science', 'biochemistry', 'biophysics',
                           'organic chemistry', 'quantum physics', 'astrophysics', 'genetics'],
                "priority": 9
            },
            {
                "name": "Engineering",
                "keywords": ['engineering', 'electrical', 'mechanical', 'civil', 'chemical', 'aerospace',
                           'computer engineering', 'software engineering', 'robotics', 'automation',
                           'structural', 'materials', 'biomedical', 'industrial', 'systems'],
                "priority": 10
            },
            {
                "name": "Art & Humanities",
                "keywords": ['art', 'history', 'literature', 'philosophy', 'music', 'drama', 'theater',
                           'film', 'creative writing', 'poetry', 'linguistics', 'language',
                           'cultural studies', 'anthropology', 'sociology', 'political science'],
                "priority": 11
            }
        ]
        
        # Sort categories by priority
        category_mapping.sort(key=lambda x: x["priority"])
        
        # Process each course
        for idx, row in course_recommender.data.iterrows():
            course = {
                "course_id": int(idx),
                "title": row['Course Name'],
                "university": row['University'],
                "difficulty": row['Difficulty Level'],
                "rating": float(row['Course Rating']) if pd.notna(row['Course Rating']) else 0.0,
                "url": row['Course URL'],
                "description": row['Course Description'] if pd.notna(row['Course Description']) else '',
                "skills": row['Skills'] if pd.notna(row['Skills']) else ''
            }
            
            # Prepare content for matching (convert to lowercase)
            content = f"{course['title']} {course['description']} {course['skills']}".lower()
            
            # Try to match with categories in priority order
            assigned = False
            for category_info in category_mapping:
                category_name = category_info["name"]
                keywords = category_info["keywords"]
                
                # Check if any keyword matches
                for keyword in keywords:
                    if keyword.lower() in content:
                        categories[category_name].append(course)
                        assigned = True
                        break
                if assigned:
                    break
            
            # If not assigned to any specific category, put in "Other"
            if not assigned:
                categories["Other"].append(course)
        
        # Remove empty categories
        categories = {k: v for k, v in categories.items() if v}
        
        # Calculate statistics
        category_stats = {}
        total_courses = 0
        for category, courses in categories.items():
            category_stats[category] = len(courses)
            total_courses += len(courses)
        
        return {
            "success": True,
            "categories": categories,
            "statistics": {
                "total_categories": len(categories),
                "total_courses": total_courses,
                "category_counts": category_stats,
                "average_courses_per_category": total_courses / len(categories) if categories else 0
            },
            "total_courses": total_courses
        }
        
    except Exception as e:
        print(f"❌ Error getting categorized courses: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get categorized courses: {str(e)}")

@router.post("/generate-recommendations")
async def generate_recommendations(user_id: str = Form(...)):
    """Generate course recommendations for user using YOUR Streamlit model"""
    try:
        user = users_collection.find_one({"_id": ObjectId(user_id)})
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        interests = user.get('interests', [])
        goals = user.get('learning_goals', [])
        
        if not interests:
            interests = ["programming", "technology", "computer science"]
            print(f"⚠️ No interests found for user {user_id}, using defaults")
        
        combined = interests + goals
        recommendations = course_recommender.recommend_by_profile(combined, top_n=15)
        
        user_progress = list(user_course_progress_collection.find({"user_id": user_id}))
        enrolled_courses = {p['course_title'] for p in user_progress}
        
        for rec in recommendations:
            rec['enrolled'] = rec['title'] in enrolled_courses
            
            if rec['enrolled']:
                course_progress = next(
                    (p for p in user_progress if p['course_title'] == rec['title']), 
                    None
                )
                if course_progress:
                    rec['progress'] = course_progress.get('progress', 0)
                    rec['completed'] = course_progress.get('completed', False)
                else:
                    rec['progress'] = 0
                    rec['completed'] = False
        
        recommendation_doc = {
            "user_id": user_id,
            "recommendations": recommendations,
            "generated_at": datetime.now(),
            "based_on": {
                "interests": interests,
                "goals": goals
            }
        }
        
        result = course_recommendations_collection.insert_one(recommendation_doc)
        
        users_collection.update_one(
            {"_id": ObjectId(user_id)},
            {"$set": {"last_recommendation": datetime.now()}}
        )
        
        return {
            "success": True,
            "message": "Course recommendations generated successfully",
            "recommendation_id": str(result.inserted_id),
            "recommendations": recommendations,
            "count": len(recommendations),
            "based_on": {
                "interests": interests,
                "goals": goals
            }
        }
        
    except Exception as e:
        print(f"❌ Error generating recommendations: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to generate recommendations: {str(e)}")

@router.get("/get-recommendations/{user_id}")
async def get_recommendations(user_id: str):
    """Get saved course recommendations for user (FILTERS OUT ENROLLED COURSES)"""
    try:
        user_progress = list(user_course_progress_collection.find({"user_id": user_id}))
        enrolled_course_titles = {p['course_title'] for p in user_progress}
        
        recs = list(course_recommendations_collection.find(
            {"user_id": user_id},
            sort=[("generated_at", -1)],
            limit=1
        ))
        
        if recs:
            recommendations = recs[0].get("recommendations", [])
            
            filtered_recommendations = []
            for rec in recommendations:
                if rec.get('title') not in enrolled_course_titles:
                    rec['enrolled'] = False
                    rec['course_id'] = rec.get('course_id', random.randint(1000, 9999))
                    rec['university'] = rec.get('university', 'Unknown University')
                    rec['difficulty'] = rec.get('difficulty', 'Beginner')
                    rec['rating'] = rec.get('rating', 4.0)
                    rec['url'] = rec.get('url', '#')
                    rec['description'] = rec.get('description', 'No description available.')
                    rec['skills'] = rec.get('skills', '')
                    rec['match_score'] = rec.get('match_score', 0.5)
                    filtered_recommendations.append(rec)
            
            return {
                "success": True,
                "recommendations": filtered_recommendations,
                "generated_at": recs[0].get("generated_at"),
                "count": len(filtered_recommendations),
                "source": "saved_recommendations",
                "filtered_out": len(recommendations) - len(filtered_recommendations)
            }
        
        user = users_collection.find_one({"_id": ObjectId(user_id)})
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        interests = user.get('interests', ["programming", "technology"])
        recommendations = course_recommender.recommend_by_profile(interests, top_n=15)
        
        filtered_recommendations = []
        for rec in recommendations:
            if rec.get('title') not in enrolled_course_titles:
                rec['enrolled'] = False
                rec['course_id'] = rec.get('course_id', random.randint(1000, 9999))
                rec['university'] = rec.get('university', 'Unknown University')
                rec['difficulty'] = rec.get('difficulty', 'Beginner')
                rec['rating'] = rec.get('rating', 4.0)
                rec['url'] = rec.get('url', '#')
                rec['description'] = rec.get('description', 'No description available.')
                rec['skills'] = rec.get('skills', '')
                rec['match_score'] = rec.get('match_score', 0.5)
                filtered_recommendations.append(rec)
        
        return {
            "success": True,
            "recommendations": filtered_recommendations,
            "generated_at": datetime.now(),
            "count": len(filtered_recommendations),
            "source": "generated_on_demand",
            "filtered_out": len(recommendations) - len(filtered_recommendations)
        }
        
    except Exception as e:
        print(f"❌ Error getting recommendations: {e}")
        sample_recommendations = [
            {
                "course_id": 1,
                "title": "Introduction to Python Programming",
                "university": "University of Michigan",
                "difficulty": "Beginner",
                "rating": 4.8,
                "match_score": 0.95,
                "description": "Learn Python programming fundamentals for beginners.",
                "skills": "Python, Programming, Computer Science",
                "url": "#",
                "enrolled": False
            },
            {
                "course_id": 2,
                "title": "Machine Learning Fundamentals",
                "university": "Stanford University",
                "difficulty": "Intermediate",
                "rating": 4.7,
                "match_score": 0.88,
                "description": "Introduction to machine learning concepts and algorithms.",
                "skills": "Machine Learning, Python, Statistics",
                "url": "#",
                "enrolled": False
            }
        ]
        
        return {
            "success": True,
            "recommendations": sample_recommendations,
            "generated_at": datetime.now(),
            "count": len(sample_recommendations),
            "source": "sample_data",
            "error": str(e)
        }

@router.post("/enroll-course")
async def enroll_course(
    user_id: str = Form(...),
    course_id: int = Form(...),
    course_title: str = Form(...)
):
    """Enroll user in a course"""
    try:
        user = users_collection.find_one({"_id": ObjectId(user_id)})
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        existing_enrollment = user_course_progress_collection.find_one({
            "user_id": user_id,
            "course_id": course_id
        })
        
        if existing_enrollment:
            return {
                "success": True,
                "message": "Already enrolled in this course",
                "enrollment": {
                    "course_id": existing_enrollment['course_id'],
                    "course_title": existing_enrollment['course_title'],
                    "progress": existing_enrollment.get('progress', 0),
                    "enrolled_at": existing_enrollment['enrolled_at']
                }
            }
        
        enrollment_doc = {
            "user_id": user_id,
            "course_id": course_id,
            "course_title": course_title,
            "progress": 0,
            "completed": False,
            "enrolled_at": datetime.now(),
            "last_accessed": datetime.now(),
            "quiz_scores": [],
            "time_spent": 0,
            "completed_modules": [],
            "notes": "",
            "rating": None
        }
        
        result = user_course_progress_collection.insert_one(enrollment_doc)
        
        users_collection.update_one(
            {"_id": ObjectId(user_id)},
            {"$addToSet": {"enrolled_courses": {
                "course_id": course_id,
                "course_title": course_title,
                "enrolled_at": datetime.now()
            }}}
        )
        
        users_collection.update_one(
            {"_id": ObjectId(user_id)},
            {"$inc": {"points": 10}}
        )
        
        return {
            "success": True,
            "message": "Successfully enrolled in course",
            "enrollment_id": str(result.inserted_id),
            "course": {
                "id": course_id,
                "title": course_title
            },
            "points_earned": 10
        }
        
    except Exception as e:
        print(f"❌ Error enrolling in course: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to enroll in course: {str(e)}")

@router.post("/update-course-progress")
async def update_course_progress(
    user_id: str = Form(...),
    course_id: int = Form(...),
    progress: float = Form(...),
    quiz_score: float = Form(None),
    time_spent: int = Form(0),
    module_completed: str = Form(None)
):
    """Update user's progress in a course"""
    try:
        progress = max(0, min(100, progress))
        
        update_data = {
            "$set": {
                "progress": progress,
                "last_accessed": datetime.now(),
                "completed": progress >= 100
            },
            "$inc": {"time_spent": time_spent}
        }
        
        if quiz_score is not None:
            update_data["$push"] = {
                "quiz_scores": {
                    "score": quiz_score,
                    "date": datetime.now(),
                    "max_score": 100
                }
            }
        
        if module_completed:
            update_data["$addToSet"] = {"completed_modules": module_completed}
        
        result = user_course_progress_collection.update_one(
            {
                "user_id": user_id,
                "course_id": course_id
            },
            update_data
        )
        
        if result.modified_count == 0:
            raise HTTPException(status_code=404, detail="Course enrollment not found")
        
        if progress >= 100:
            users_collection.update_one(
                {"_id": ObjectId(user_id)},
                {
                    "$inc": {"points": 100},
                    "$addToSet": {"completed_courses": course_id}
                }
            )
            
            course_progress = user_course_progress_collection.find_one({
                "user_id": user_id,
                "course_id": course_id
            })
            
            return {
                "success": True,
                "message": "Congratulations! Course completed!",
                "progress": progress,
                "completed": True,
                "points_earned": 100,
                "total_time_spent": course_progress.get('time_spent', 0) if course_progress else time_spent
            }
        
        return {
            "success": True,
            "message": "Progress updated successfully",
            "progress": progress,
            "completed": False,
            "points_earned": 0
        }
        
    except Exception as e:
        print(f"❌ Error updating course progress: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to update progress: {str(e)}")

@router.get("/course-progress/{user_id}")
async def get_course_progress(user_id: str):
    """Get all course progress for a user"""
    try:
        progress_list = list(user_course_progress_collection.find({"user_id": user_id}))
        
        formatted_progress = []
        total_time_spent = 0
        total_quizzes = 0
        average_quiz_score = 0
        
        for progress in progress_list:
            quiz_scores = progress.get('quiz_scores', [])
            total_quizzes += len(quiz_scores)
            if quiz_scores:
                avg_score = sum(q['score'] for q in quiz_scores) / len(quiz_scores)
                average_quiz_score += avg_score
            
            total_time_spent += progress.get('time_spent', 0)
            
            formatted_progress.append({
                "course_id": progress['course_id'],
                "course_title": progress['course_title'],
                "progress": progress.get('progress', 0),
                "completed": progress.get('completed', False),
                "enrolled_at": progress['enrolled_at'].isoformat() if isinstance(progress['enrolled_at'], datetime) else progress['enrolled_at'],
                "last_accessed": progress['last_accessed'].isoformat() if isinstance(progress['last_accessed'], datetime) else progress['last_accessed'],
                "time_spent": progress.get('time_spent', 0),
                "quiz_count": len(quiz_scores),
                "average_quiz_score": sum(q['score'] for q in quiz_scores) / len(quiz_scores) if quiz_scores else 0,
                "completed_modules": progress.get('completed_modules', [])
            })
        
        total_courses = len(progress_list)
        completed_courses = sum(1 for p in progress_list if p.get('completed', False))
        average_progress = sum(p.get('progress', 0) for p in progress_list) / total_courses if total_courses > 0 else 0
        average_quiz_score = average_quiz_score / total_quizzes if total_quizzes > 0 else 0
        
        return {
            "success": True,
            "progress": formatted_progress,
            "statistics": {
                "total_courses": total_courses,
                "completed_courses": completed_courses,
                "in_progress_courses": total_courses - completed_courses,
                "average_progress": round(average_progress, 2),
                "total_time_spent": total_time_spent,
                "total_quizzes": total_quizzes,
                "average_quiz_score": round(average_quiz_score, 2)
            }
        }
        
    except Exception as e:
        print(f"❌ Error getting course progress: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get course progress: {str(e)}")

@router.get("/browse-courses")
async def browse_courses(
    search: str = "",
    difficulty: str = "all",
    min_rating: float = 0,
    limit: int = 20
):
    """Browse and search all available courses"""
    try:
        courses = course_recommender.search_courses(search, difficulty, min_rating, limit)
        
        return {
            "success": True,
            "courses": courses,
            "total": len(courses),
            "total_available": len(course_recommender.data) if course_recommender.data else 0,
            "filters": {
                "search": search,
                "difficulty": difficulty,
                "min_rating": min_rating
            }
        }
        
    except Exception as e:
        print(f"❌ Error browsing courses: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to browse courses: {str(e)}")

@router.get("/similar-courses/{course_title}")
async def get_similar_courses(course_title: str, limit: int = 5):
    """Get courses similar to a given course"""
    try:
        similar_courses = course_recommender.recommend_similar_courses(course_title, top_n=limit)
        
        formatted_courses = []
        for i, course in enumerate(similar_courses):
            formatted_courses.append({
                "course_id": i + 1000,
                "title": course.get('title', f"Similar Course {i+1}"),
                "university": course.get('university', 'Various Universities'),
                "difficulty": course.get('difficulty', 'Intermediate'),
                "rating": float(course.get('rating', 4.0)),
                "url": course.get('url', '#'),
                "description": course.get('description', f'Course similar to {course_title}'),
                "skills": course.get('skills', ''),
                "similarity": course.get('similarity', 0.7),
                "match_score": course.get('similarity', 0.7) or 0.7
            })
        
        return {
            "success": True,
            "original_course": course_title,
            "similar_courses": formatted_courses,
            "count": len(formatted_courses)
        }
        
    except Exception as e:
        print(f"❌ Error getting similar courses: {e}")
        sample_courses = [
            {
                "course_id": 101,
                "title": f"Advanced {course_title}",
                "university": "University of Technology",
                "difficulty": "Advanced",
                "rating": 4.5,
                "url": "#",
                "description": f"Advanced concepts and applications of {course_title}",
                "skills": f"{course_title}, Advanced Topics",
                "similarity": 0.85,
                "match_score": 0.85
            },
            {
                "course_id": 102,
                "title": f"{course_title} Fundamentals",
                "university": "Learning University",
                "difficulty": "Beginner",
                "rating": 4.2,
                "url": "#",
                "description": f"Basic concepts and introduction to {course_title}",
                "skills": f"{course_title}, Fundamentals",
                "similarity": 0.75,
                "match_score": 0.75
            }
        ]
        
        return {
            "success": True,
            "original_course": course_title,
            "similar_courses": sample_courses,
            "count": len(sample_courses),
            "note": "Sample data returned due to error"
        }

@router.get("/all-courses")
async def get_all_courses(limit: int = 50):
    """Get all available courses"""
    try:
        if not course_recommender.initialized or course_recommender.data is None:
            return {
                "success": True,
                "courses": [],
                "message": "Course data not loaded"
            }
        
        courses_list = []
        for idx, row in course_recommender.data.head(limit).iterrows():
            courses_list.append({
                "course_id": int(idx),
                "title": row['Course Name'],
                "university": row['University'],
                "difficulty": row['Difficulty Level'],
                "rating": float(row['Course Rating']),
                "url": row['Course URL']
            })
        
        return {
            "success": True,
            "courses": courses_list,
            "total": len(course_recommender.data),
            "returned": len(courses_list)
        }
        
    except Exception as e:
        print(f"❌ Error getting all courses: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get courses: {str(e)}")

@router.get("/course/{course_id}")
async def get_course_details(course_id: int):
    """Get details of a specific course"""
    try:
        if not course_recommender.initialized or course_recommender.data is None:
            raise HTTPException(status_code=404, detail="Course data not loaded")
        
        if course_id < 0 or course_id >= len(course_recommender.data):
            raise HTTPException(status_code=404, detail="Course not found")
        
        course = course_recommender.data.iloc[course_id]
        
        return {
            "success": True,
            "course": {
                "course_id": course_id,
                "title": course['Course Name'],
                "university": course['University'],
                "difficulty": course['Difficulty Level'],
                "rating": float(course['Course Rating']) if pd.notna(course['Course Rating']) else 0.0,
                "url": course['Course URL'],
                "description": course['Course Description'],
                "skills": course['Skills'] if pd.notna(course['Skills']) else "",
                "full_description": course['Course Description']
            }
        }
        
    except Exception as e:
        print(f"❌ Error getting course details: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get course details: {str(e)}")

@router.post("/save-course-note")
async def save_course_note(
    user_id: str = Form(...),
    course_id: int = Form(...),
    note: str = Form(...)
):
    """Save a note for a course"""
    try:
        result = user_course_progress_collection.update_one(
            {
                "user_id": user_id,
                "course_id": course_id
            },
            {
                "$set": {
                    "notes": note,
                    "last_accessed": datetime.now()
                }
            }
        )
        
        if result.modified_count == 0:
            raise HTTPException(status_code=404, detail="Course enrollment not found")
        
        return {
            "success": True,
            "message": "Note saved successfully"
        }
        
    except Exception as e:
        print(f"❌ Error saving course note: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to save note: {str(e)}")

@router.post("/rate-course")
async def rate_course(
    user_id: str = Form(...),
    course_id: int = Form(...),
    rating: float = Form(...)
):
    """Rate a completed course"""
    try:
        rating = max(1, min(5, rating))
        
        course_progress = user_course_progress_collection.find_one({
            "user_id": user_id,
            "course_id": course_id,
            "completed": True
        })
        
        if not course_progress:
            raise HTTPException(status_code=400, detail="Course must be completed before rating")
        
        result = user_course_progress_collection.update_one(
            {
                "user_id": user_id,
                "course_id": course_id
            },
            {
                "$set": {
                    "rating": rating,
                    "rated_at": datetime.now()
                }
            }
        )
        
        if result.modified_count == 0:
            raise HTTPException(status_code=404, detail="Course enrollment not found")
        
        users_collection.update_one(
            {"_id": ObjectId(user_id)},
            {"$inc": {"points": 5}}
        )
        
        return {
            "success": True,
            "message": "Course rated successfully",
            "rating": rating,
            "points_earned": 5
        }
        
    except Exception as e:
        print(f"❌ Error rating course: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to rate course: {str(e)}")

@router.get("/user-courses/{user_id}")
async def get_user_courses(user_id: str):
    """Get all courses user is enrolled in"""
    try:
        enrolled_courses = list(user_course_progress_collection.find({"user_id": user_id}))
        
        formatted_enrolled = []
        for course in enrolled_courses:
            formatted_enrolled.append({
                "course_id": course.get('course_id'),
                "title": course.get('course_title'),
                "progress": course.get('progress', 0),
                "completed": course.get('completed', False),
                "enrolled_at": course.get('enrolled_at').isoformat() if isinstance(course.get('enrolled_at'), datetime) else course.get('enrolled_at'),
                "university": "Various Universities",
                "rating": course.get('rating')
            })
        
        user = users_collection.find_one({"_id": ObjectId(user_id)})
        
        return {
            "success": True,
            "enrolled_courses": formatted_enrolled,
            "user_interests": user.get('interests', []) if user else [],
            "total_enrolled": len(enrolled_courses),
            "total_completed": sum(1 for c in enrolled_courses if c.get('completed', False))
        }
        
    except Exception as e:
        print(f"❌ Error getting user courses: {e}")
        return {
            "success": True,
            "enrolled_courses": [],
            "user_interests": [],
            "total_enrolled": 0,
            "total_completed": 0
        }

@router.get("/course-stats/{user_id}")
async def get_course_stats(user_id: str):
    """Get detailed course statistics for user"""
    try:
        progress_data = await get_course_progress(user_id)
        
        quiz_scores = list(quiz_scores_collection.find({"user_id": user_id}))
        
        total_quizzes = len(quiz_scores)
        quiz_scores_list = [s.get("percentage", 0) for s in quiz_scores]
        average_quiz_score = sum(quiz_scores_list) / total_quizzes if total_quizzes > 0 else 0
        
        user = users_collection.find_one({"_id": ObjectId(user_id)})
        user_points = user.get("points", 0) if user else 0
        
        total_learning_time = progress_data.get("statistics", {}).get("total_time_spent", 0)
        
        return {
            "success": True,
            "statistics": {
                **progress_data.get("statistics", {}),
                "quiz_performance": {
                    "total_quizzes": total_quizzes,
                    "average_score": round(average_quiz_score, 2),
                    "best_score": max(quiz_scores_list) if quiz_scores_list else 0,
                    "worst_score": min(quiz_scores_list) if quiz_scores_list else 0,
                },
                "learning_consistency": {
                    "streak_days": user.get("streak_days", 0) if user else 0,
                    "total_points": user_points,
                    "level": "Beginner" if user_points < 100 else "Intermediate" if user_points < 500 else "Advanced"
                }
            }
        }
        
    except Exception as e:
        print(f"❌ Error getting course stats: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get course statistics: {str(e)}")

@router.get("/user-profile/{user_id}")
async def get_user_profile(user_id: str):
    """Get comprehensive user profile data"""
    try:
        user = users_collection.find_one({"_id": ObjectId(user_id)})
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        enrolled_courses = list(user_course_progress_collection.find({"user_id": user_id}))
        
        user_docs = list(documents_collection.find().sort("upload_time", -1).limit(20))
        
        user_outputs = list(outputs_collection.find({}).sort("created_at", -1).limit(50))
        
        course_stats_response = await get_course_progress(user_id)
        course_stats = course_stats_response.get("statistics", {}) if isinstance(course_stats_response, dict) else {}
        
        quiz_scores = list(quiz_scores_collection.find({"user_id": user_id}))
        
        return {
            "success": True,
            "user": {
                "id": str(user["_id"]),
                "name": user.get("name"),
                "email": user.get("email"),
                "age": user.get("age"),
                "education_level": user.get("education_level"),
                "learning_goals": user.get("learning_goals", []),
                "interests": user.get("interests", []),
                "experience_level": user.get("experience_level", "beginner"),
                "created_at": user.get("created_at"),
                "last_login": user.get("last_login"),
                "streak_days": user.get("streak_days", 0),
                "total_learning_time": user.get("total_learning_time", 0),
                "points": user.get("points", 0)
            },
            "enrolled_courses": [
                {
                    "course_id": course.get("course_id"),
                    "title": course.get("course_title"),
                    "university": "Various Universities",
                    "progress": course.get("progress", 0),
                    "completed": course.get("completed", False),
                    "enrolled_at": course.get("enrolled_at"),
                    "last_accessed": course.get("last_accessed")
                }
                for course in enrolled_courses
            ],
            "documents": [
                {
                    "id": str(doc["_id"]),
                    "filename": doc.get("filename", "Unknown"),
                    "content_preview": doc.get("content", "")[:150] + "..." if len(doc.get("content", "")) > 150 else doc.get("content", ""),
                    "upload_time": doc.get("upload_time"),
                    "size": doc.get("size", 0),
                    "pages": doc.get("pages", 0)
                }
                for doc in user_docs
            ],
            "history": [
                {
                    "id": str(output["_id"]),
                    "feature": output.get("feature", "unknown"),
                    "topic": output.get("topic", ""),
                    "output": output.get("output", "")[:200] + "..." if output.get("output", "") else "",
                    "difficulty": output.get("difficulty", ""),
                    "created_at": output.get("created_at")
                }
                for output in user_outputs
            ],
            "stats": course_stats,
            "quiz_scores": [
                {
                    "score": score.get("score", 0),
                    "max_score": score.get("max_score", 100),
                    "percentage": score.get("percentage", 0),
                    "topic": score.get("topic", ""),
                    "submitted_at": score.get("submitted_at")
                }
                for score in quiz_scores
            ]
        }
        
    except Exception as e:
        print(f"❌ Error getting user profile: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get user profile: {str(e)}")

@router.post("/change-password/{user_id}")
async def change_password(
    user_id: str,
    current_password: str = Form(...),
    new_password: str = Form(...)
):
    """Change user password"""
    try:
        user = users_collection.find_one({"_id": ObjectId(user_id)})
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        stored_password = user.get("password", "")
        if stored_password != current_password:
            raise HTTPException(status_code=401, detail="Current password is incorrect")
        
        result = users_collection.update_one(
            {"_id": ObjectId(user_id)},
            {"$set": {"password": new_password, "updated_at": datetime.now()}}
        )
        
        if result.modified_count == 0:
            raise HTTPException(status_code=500, detail="Failed to update password")
        
        return {
            "success": True,
            "message": "Password updated successfully"
        }
        
    except Exception as e:
        print(f"❌ Error changing password: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to change password: {str(e)}")

@router.get("/user-documents/{user_id}")
async def get_user_documents(user_id: str, limit: int = 20):
    """Get user's uploaded documents"""
    try:
        documents = list(documents_collection.find().sort("upload_time", -1).limit(limit))
        
        formatted_docs = []
        for doc in documents:
            formatted_docs.append({
                "id": str(doc["_id"]),
                "filename": doc.get("filename", "Unknown"),
                "content_preview": doc.get("content", "")[:150] + "..." if len(doc.get("content", "")) > 150 else doc.get("content", ""),
                "upload_time": doc.get("upload_time", datetime.now()),
                "size": doc.get("size", 0),
                "pages": doc.get("pages", 0)
            })
        
        return {
            "success": True,
            "documents": formatted_docs,
            "count": len(formatted_docs)
        }
        
    except Exception as e:
        print(f"❌ Error getting user documents: {e}")
        return {
            "success": True,
            "documents": [],
            "count": 0
        }