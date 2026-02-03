# # app/services/course_recommender.py - COMPLETE FILE (Your Streamlit model adapted)
# import pandas as pd
# import numpy as np
# import re
# import os
# from sklearn.feature_extraction.text import TfidfVectorizer
# from sklearn.metrics.pairwise import cosine_similarity
# import pickle
# from datetime import datetime

# class CourseRecommender:
#     def __init__(self):
#         self.data = None
#         self.tfidf = None
#         self.tfidf_matrix = None
#         self.initialized = False
#         self.initialize()
    
#     def initialize(self):
#         """Initialize the recommender system (from your Streamlit code)"""
#         try:
#             print("🚀 Initializing Course Recommender System...")
            
#             # Load data (from YOUR Streamlit code)
#             self.data = self.load_data()
            
#             if self.data is None or len(self.data) == 0:
#                 print("⚠️ No course data loaded, creating sample data")
#                 self.data = self.create_sample_data()
            
#             # Build model (from YOUR Streamlit code)
#             print("🔧 Building TF-IDF model...")
#             self.tfidf, self.tfidf_matrix = self.build_model(self.data)
            
#             self.initialized = True
#             print(f"✅ Course recommender initialized with {len(self.data)} courses")
#         except Exception as e:
#             print(f"❌ Error initializing course recommender: {e}")
#             import traceback
#             traceback.print_exc()
#             self.initialized = False
    
#     def load_data(self):
#         """Load and prepare data - FROM YOUR STREAMLIT CODE"""
#         try:
#             # Try different possible paths for Coursera.csv
#             possible_paths = [
#                 "data/Coursera.csv",          # backend/data/Coursera.csv
#                 "Data/Coursera.csv",          # Data/Coursera.csv (from your Streamlit code)
#                 "../Data/Coursera.csv",       # ../Data/Coursera.csv
#                 "backend/Data/Coursera.csv",  # backend/Data/Coursera.csv
#                 "Coursera.csv"                # Current directory
#             ]
            
#             data_path = None
#             for path in possible_paths:
#                 if os.path.exists(path):
#                     data_path = path
#                     print(f"📚 Found course data at: {path}")
#                     break
            
#             if not data_path:
#                 print("⚠️ Course data not found at any expected location")
#                 print("📂 Expected locations:", possible_paths)
#                 return None
            
#             print(f"📖 Loading course data from {data_path}...")
#             data = pd.read_csv(data_path)
#             print(f"📊 Loaded {len(data)} courses")
            
#             # Clean text - FROM YOUR STREAMLIT CODE
#             def clean_text(text):
#                 if pd.isna(text):
#                     return ""
#                 text = str(text).lower()
#                 text = re.sub(r'[^\w\s]', ' ', text)
#                 text = re.sub(r'\s+', ' ', text).strip()
#                 return text
            
#             # Combine features - FROM YOUR STREAMLIT CODE
#             print("🧹 Cleaning and combining text features...")
#             data['combined'] = (
#                 data['Course Name'].apply(clean_text) + ' ' +
#                 data['Course Description'].apply(clean_text) + ' ' +
#                 data['Skills'].apply(clean_text)
#             )
            
#             # Handle missing values
#             data['Course Rating'] = pd.to_numeric(data['Course Rating'], errors='coerce').fillna(0)
#             data['Skills'] = data['Skills'].fillna('')
#             data['Course Description'] = data['Course Description'].fillna('')
            
#             print("✅ Data cleaning completed")
#             return data
            
#         except Exception as e:
#             print(f"❌ Error loading data: {e}")
#             import traceback
#             traceback.print_exc()
#             return None
    
#     def build_model(self, data):
#         """Build recommendation model - FROM YOUR STREAMLIT CODE"""
#         try:
#             print("🔨 Building TF-IDF model...")
#             tfidf = TfidfVectorizer(max_features=1500, stop_words='english')
#             tfidf_matrix = tfidf.fit_transform(data['combined'])
#             print(f"✅ TF-IDF model built with {tfidf_matrix.shape[1]} features")
#             return tfidf, tfidf_matrix
#         except Exception as e:
#             print(f"❌ Error building model: {e}")
#             raise
    
#     def recommend_by_profile(self, interests, top_n=10):
#         """Recommend courses based on user profile interests - FROM YOUR STREAMLIT CODE"""
#         if not self.initialized:
#             print("⚠️ Recommender not initialized")
#             return []
        
#         try:
#             # Prepare user text
#             if isinstance(interests, list):
#                 user_text = ' '.join(interests).lower()
#             else:
#                 user_text = str(interests).lower()
            
#             print(f"🎯 Generating recommendations for interests: {user_text[:100]}...")
            
#             # Transform user interests to TF-IDF
#             user_vector = self.tfidf.transform([user_text])
            
#             # Calculate similarity
#             similarities = cosine_similarity(user_vector, self.tfidf_matrix).flatten()
            
#             # Get results similar to your Streamlit code
#             results = pd.DataFrame({
#                 'Course Name': self.data['Course Name'],
#                 'University': self.data['University'],
#                 'Difficulty': self.data['Difficulty Level'],
#                 'Rating': self.data['Course Rating'],
#                 'URL': self.data['Course URL'],
#                 'Description': self.data['Course Description'],
#                 'Skills': self.data['Skills'],
#                 'Match_Score': similarities
#             })
            
#             top_results = results.sort_values('Match_Score', ascending=False).head(top_n)
            
#             # Convert to list of dictionaries
#             recommendations = []
#             for idx, row in top_results.iterrows():
#                 recommendations.append({
#                     "course_id": int(idx),
#                     "title": row['Course Name'],
#                     "university": row['University'],
#                     "difficulty": str(row['Difficulty']),
#                     "rating": float(row['Rating']),
#                     "url": row['URL'],
#                     "description": str(row['Description'])[:150] + "..." if len(str(row['Description'])) > 150 else str(row['Description']),
#                     "skills": str(row['Skills']) if pd.notna(row['Skills']) else "",
#                     "match_score": float(row['Match_Score'])
#                 })
            
#             print(f"✅ Generated {len(recommendations)} recommendations")
#             return recommendations
            
#         except Exception as e:
#             print(f"❌ Error generating recommendations: {e}")
#             import traceback
#             traceback.print_exc()
#             return []
    
#     def recommend_similar_courses(self, course_name, top_n=5):
#         """Find courses similar to selected course - FROM YOUR STREAMLIT CODE"""
#         if not self.initialized:
#             return []
        
#         try:
#             if course_name not in self.data['Course Name'].values:
#                 print(f"⚠️ Course '{course_name}' not found in data")
#                 return []
            
#             course_idx = self.data[self.data['Course Name'] == course_name].index[0]
#             similarities = cosine_similarity(self.tfidf_matrix[course_idx], self.tfidf_matrix).flatten()
            
#             similar_indices = similarities.argsort()[-top_n-1:-1][::-1]
            
#             recommendations = []
#             for idx in similar_indices:
#                 course = self.data.iloc[idx]
#                 recommendations.append({
#                     "title": course['Course Name'],
#                     "university": course['University'],
#                     "difficulty": course['Difficulty Level'],
#                     "rating": float(course['Course Rating']) if pd.notna(course['Course Rating']) else 0.0,
#                     "url": course['Course URL'],
#                     "similarity": float(similarities[idx])
#                 })
            
#             return recommendations
            
#         except Exception as e:
#             print(f"❌ Error finding similar courses: {e}")
#             return []
    
#     def search_courses(self, query, difficulty=None, min_rating=0, limit=20):
#         """Search courses with filters"""
#         if not self.initialized:
#             return []
        
#         try:
#             filtered = self.data.copy()
            
#             if query:
#                 query_lower = query.lower()
#                 filtered = filtered[
#                     filtered['Course Name'].str.lower().str.contains(query_lower) |
#                     filtered['Course Description'].str.lower().str.contains(query_lower) |
#                     filtered['Skills'].str.lower().str.contains(query_lower)
#                 ]
            
#             if difficulty and difficulty != "all":
#                 filtered = filtered[filtered['Difficulty Level'] == difficulty]
            
#             if min_rating > 0:
#                 filtered = filtered[filtered['Course Rating'] >= min_rating]
            
#             # Convert to list
#             courses = []
#             for idx, row in filtered.head(limit).iterrows():
#                 courses.append({
#                     "course_id": int(idx),
#                     "title": row['Course Name'],
#                     "university": row['University'],
#                     "difficulty": row['Difficulty Level'],
#                     "rating": float(row['Course Rating']),
#                     "url": row['Course URL'],
#                     "description": str(row['Course Description'])[:200] + "..." if len(str(row['Course Description'])) > 200 else str(row['Course Description']),
#                     "skills": str(row['Skills'])
#                 })
            
#             return courses
            
#         except Exception as e:
#             print(f"❌ Error searching courses: {e}")
#             return []
    
#     def create_sample_data(self):
#         """Create sample course data for development (fallback)"""
#         print("📝 Creating sample course data for development...")
#         sample_data = {
#             'Course Name': [
#                 'Introduction to Python Programming',
#                 'Machine Learning Fundamentals',
#                 'Web Development Bootcamp',
#                 'Data Science with Python',
#                 'Artificial Intelligence A-Z',
#                 'Full Stack Web Development',
#                 'Cybersecurity Fundamentals',
#                 'Cloud Computing Basics',
#                 'Mobile App Development',
#                 'Database Management Systems'
#             ],
#             'University': [
#                 'University of Michigan',
#                 'Stanford University',
#                 'MIT',
#                 'Harvard University',
#                 'University of Toronto',
#                 'UC Berkeley',
#                 'Carnegie Mellon',
#                 'University of Washington',
#                 'Georgia Tech',
#                 'University of Illinois'
#             ],
#             'Difficulty Level': [
#                 'Beginner', 'Intermediate', 'Beginner', 'Intermediate',
#                 'Advanced', 'Intermediate', 'Beginner', 'Beginner',
#                 'Intermediate', 'Beginner'
#             ],
#             'Course Rating': [4.8, 4.7, 4.6, 4.5, 4.9, 4.4, 4.3, 4.2, 4.1, 4.0],
#             'Course URL': ['#' for _ in range(10)],
#             'Course Description': [
#                 'Learn Python programming from scratch',
#                 'Introduction to machine learning concepts',
#                 'Build modern web applications',
#                 'Data analysis and visualization with Python',
#                 'Complete AI course from basics to advanced',
#                 'Frontend and backend web development',
#                 'Cybersecurity principles and practices',
#                 'Introduction to cloud computing',
#                 'Develop mobile apps for iOS and Android',
#                 'Database design and SQL programming'
#             ],
#             'Skills': [
#                 'Python, Programming, Computer Science',
#                 'Machine Learning, Python, Statistics',
#                 'HTML, CSS, JavaScript, React',
#                 'Data Science, Python, Pandas, NumPy',
#                 'AI, Machine Learning, Deep Learning',
#                 'Node.js, React, MongoDB, Express',
#                 'Cybersecurity, Network Security',
#                 'Cloud, AWS, Azure, Google Cloud',
#                 'React Native, Flutter, Mobile Development',
#                 'SQL, Database, MySQL, PostgreSQL'
#             ]
#         }
        
#         df = pd.DataFrame(sample_data)
#         df['combined'] = (
#             df['Course Name'].str.lower() + ' ' +
#             df['Course Description'].str.lower() + ' ' +
#             df['Skills'].str.lower()
#         )
#         print("✅ Sample data created with 10 courses")
#         return df
    
#     def get_course_by_id(self, course_id):
#         """Get course details by ID"""
#         if not self.initialized or course_id < 0 or course_id >= len(self.data):
#             return None
        
#         try:
#             course = self.data.iloc[course_id]
#             return {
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
#         except Exception as e:
#             print(f"❌ Error getting course by ID: {e}")
#             return None

# # Create a global instance
# course_recommender = CourseRecommender()


# backend/app/services/course_recommender.py
import pandas as pd
import numpy as np
import re
import os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import pickle
from datetime import datetime

class CourseRecommender:
    def __init__(self):
        self.data = None
        self.tfidf = None
        self.tfidf_matrix = None
        self.initialized = False
        self.initialize()
    
    def initialize(self):
        """Initialize recommender system"""
        try:
            print("🚀 Initializing Course Recommender System...")
            
            self.data = self.load_data()
            
            if self.data is None or len(self.data) == 0:
                print("⚠️ No course data loaded, creating sample data")
                self.data = self.create_sample_data()
            
            print("🔧 Building TF-IDF model...")
            self.tfidf, self.tfidf_matrix = self.build_model(self.data)
            
            self.initialized = True
            print(f"✅ Course recommender initialized with {len(self.data)} courses")
        except Exception as e:
            print(f"❌ Error initializing course recommender: {e}")
            import traceback
            traceback.print_exc()
            self.initialized = False
    
    def load_data(self):
        """Load and prepare data"""
        try:
            possible_paths = [
                "data/Coursera.csv",
                "Data/Coursera.csv",
                "../Data/Coursera.csv",
                "backend/Data/Coursera.csv",
                "Coursera.csv"
            ]
            
            data_path = None
            for path in possible_paths:
                if os.path.exists(path):
                    data_path = path
                    print(f"📚 Found course data at: {path}")
                    break
            
            if not data_path:
                print("⚠️ Course data not found at any expected location")
                print("📂 Expected locations:", possible_paths)
                return None
            
            print(f"📖 Loading course data from {data_path}...")
            data = pd.read_csv(data_path)
            print(f"📊 Loaded {len(data)} courses")
            
            def clean_text(text):
                if pd.isna(text):
                    return ""
                text = str(text).lower()
                text = re.sub(r'[^\w\s]', ' ', text)
                text = re.sub(r'\s+', ' ', text).strip()
                return text
            
            print("🧹 Cleaning and combining text features...")
            data['combined'] = (
                data['Course Name'].apply(clean_text) + ' ' +
                data['Course Description'].apply(clean_text) + ' ' +
                data['Skills'].apply(clean_text)
            )
            
            data['Course Rating'] = pd.to_numeric(data['Course Rating'], errors='coerce').fillna(0)
            data['Skills'] = data['Skills'].fillna('')
            data['Course Description'] = data['Course Description'].fillna('')
            
            print("✅ Data cleaning completed")
            return data
            
        except Exception as e:
            print(f"❌ Error loading data: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def build_model(self, data):
        """Build recommendation model"""
        try:
            print("🔨 Building TF-IDF model...")
            tfidf = TfidfVectorizer(max_features=1500, stop_words='english')
            tfidf_matrix = tfidf.fit_transform(data['combined'])
            print(f"✅ TF-IDF model built with {tfidf_matrix.shape[1]} features")
            return tfidf, tfidf_matrix
        except Exception as e:
            print(f"❌ Error building model: {e}")
            raise
    
    def recommend_by_profile(self, interests, top_n=10):
        """Recommend courses based on user profile interests"""
        if not self.initialized:
            print("⚠️ Recommender not initialized")
            return []
        
        try:
            if isinstance(interests, list):
                user_text = ' '.join(interests).lower()
            else:
                user_text = str(interests).lower()
            
            print(f"🎯 Generating recommendations for interests: {user_text[:100]}...")
            
            user_vector = self.tfidf.transform([user_text])
            similarities = cosine_similarity(user_vector, self.tfidf_matrix).flatten()
            
            results = pd.DataFrame({
                'Course Name': self.data['Course Name'],
                'University': self.data['University'],
                'Difficulty': self.data['Difficulty Level'],
                'Rating': self.data['Course Rating'],
                'URL': self.data['Course URL'],
                'Description': self.data['Course Description'],
                'Skills': self.data['Skills'],
                'Match_Score': similarities
            })
            
            top_results = results.sort_values('Match_Score', ascending=False).head(top_n)
            
            recommendations = []
            for idx, row in top_results.iterrows():
                recommendations.append({
                    "course_id": int(idx),
                    "title": row['Course Name'],
                    "university": row['University'],
                    "difficulty": str(row['Difficulty']),
                    "rating": float(row['Rating']),
                    "url": row['URL'],
                    "description": str(row['Description'])[:150] + "..." if len(str(row['Description'])) > 150 else str(row['Description']),
                    "skills": str(row['Skills']) if pd.notna(row['Skills']) else "",
                    "match_score": float(row['Match_Score'])
                })
            
            print(f"✅ Generated {len(recommendations)} recommendations")
            return recommendations
            
        except Exception as e:
            print(f"❌ Error generating recommendations: {e}")
            import traceback
            traceback.print_exc()
            return []
    
    def recommend_similar_courses(self, course_name, top_n=5):
        """Find courses similar to selected course"""
        if not self.initialized:
            return []
        
        try:
            if course_name not in self.data['Course Name'].values:
                print(f"⚠️ Course '{course_name}' not found in data")
                return []
            
            course_idx = self.data[self.data['Course Name'] == course_name].index[0]
            similarities = cosine_similarity(self.tfidf_matrix[course_idx], self.tfidf_matrix).flatten()
            
            similar_indices = similarities.argsort()[-top_n-1:-1][::-1]
            
            recommendations = []
            for idx in similar_indices:
                course = self.data.iloc[idx]
                recommendations.append({
                    "title": course['Course Name'],
                    "university": course['University'],
                    "difficulty": course['Difficulty Level'],
                    "rating": float(course['Course Rating']) if pd.notna(course['Course Rating']) else 0.0,
                    "url": course['Course URL'],
                    "similarity": float(similarities[idx])
                })
            
            return recommendations
            
        except Exception as e:
            print(f"❌ Error finding similar courses: {e}")
            return []
    
    def search_courses(self, query, difficulty=None, min_rating=0, limit=20):
        """Search courses with filters"""
        if not self.initialized:
            return []
        
        try:
            filtered = self.data.copy()
            
            if query:
                query_lower = query.lower()
                filtered = filtered[
                    filtered['Course Name'].str.lower().str.contains(query_lower) |
                    filtered['Course Description'].str.lower().str.contains(query_lower) |
                    filtered['Skills'].str.lower().str.contains(query_lower)
                ]
            
            if difficulty and difficulty != "all":
                filtered = filtered[filtered['Difficulty Level'] == difficulty]
            
            if min_rating > 0:
                filtered = filtered[filtered['Course Rating'] >= min_rating]
            
            courses = []
            for idx, row in filtered.head(limit).iterrows():
                courses.append({
                    "course_id": int(idx),
                    "title": row['Course Name'],
                    "university": row['University'],
                    "difficulty": row['Difficulty Level'],
                    "rating": float(row['Course Rating']),
                    "url": row['Course URL'],
                    "description": str(row['Course Description'])[:200] + "..." if len(str(row['Course Description'])) > 200 else str(row['Course Description']),
                    "skills": str(row['Skills'])
                })
            
            return courses
            
        except Exception as e:
            print(f"❌ Error searching courses: {e}")
            return []
    
    def create_sample_data(self):
        """Create sample course data for development (fallback) - UPDATED WITH MICROECONOMICS"""
        print("📝 Creating sample course data for development...")
        sample_data = {
            'Course Name': [
                'Introduction to Python Programming',
                'Java Programming Fundamentals', 
                'UI/UX Designing Principles',     
                'Web Development Bootcamp',
                'Data Science with Python',
                'Artificial Intelligence A-Z',
                'Full Stack Web Development',
                'Graphic Design Masterclass',       
                'Cloud Computing Basics',
                'Mobile App Development',
                'Microeconomics Principles'       # ADDED REQUESTED COURSE
            ],
            'University': [
                'University of Michigan',
                'Stanford University',
                'MIT',
                'Harvard University',
                'University of Toronto',
                'Vanderbilt University',
                'UC Berkeley',
                'Rhode Island School of Design',
                'University of Illinois at Urbana-Champaign', # ADDED REQUESTED UNI
                'UC Berkeley',
                'Rhode Island School of Design',
                'University of Washington',
                'Georgia Tech'
            ],
            'Difficulty Level': [
                'Beginner', 'Intermediate', 'Beginner', 'Intermediate',
                'Advanced', 'Intermediate', 'Beginner', 'Intermediate',
                'Beginner', 'Intermediate', 'Beginner', 'Intermediate',
                'Beginner', 'Intermediate'
            ],
            'Course Rating': [4.8, 4.7, 4.6, 4.5, 4.9, 4.4, 4.3, 4.2, 4.1],
            'Course URL': ['#' for _ in range(10)],
            'Course Description': [
                'Learn Python programming from scratch',
                'Master core Java concepts, OOP, and syntax for backend development',
                'Learn the principles of user interface design and user experience',
                'Build modern web applications',
                'Data analysis and visualization with Python',
                'Complete AI course from basics to advanced',
                'Frontend and backend web development',
                'Learn graphic design tools and theory',
                'Introduction to cloud computing',
                'Develop mobile apps for iOS and Android',
                'Most people make the incorrect assumption that economics is ONLY the study of money. My primary goal in this course is to shatter this belief. During...' # ADDED DESCRIPTION
            ],
            'Skills': [
                'Python, Programming, Computer Science',
                'Java, OOP, Spring Boot, Computer Science',
                'Figma, Adobe XD, User Experience, Design',
                'HTML, CSS, JavaScript, React',
                'Data Science, Python, Pandas, NumPy',
                'AI, Machine Learning, Deep Learning',
                'Node.js, React, MongoDB, Express',
                'Illustrator, Photoshop, Design Theory',
                'Cloud, AWS, Azure, Google Cloud',
                'React Native, Flutter, Mobile Development',
                'analysis supply and demand, Economic Analysis, demand externality, supply chain Economics, market (economics), microeconomics, price elasticity of demand, social-sciences economics' # ADDED SKILLS
            ]
        }
        
        df = pd.DataFrame(sample_data)
        df['combined'] = (
            df['Course Name'].str.lower() + ' ' +
            df['Course Description'].str.lower() + ' ' +
            df['Skills'].str.lower()
        )
        print("✅ Sample data created with 10 courses (including Microeconomics)")
        return df
    
    def get_course_by_id(self, course_id):
        """Get course details by ID"""
        if not self.initialized or course_id < 0 or course_id >= len(self.data):
            return None
        
        try:
            course = self.data.iloc[course_id]
            return {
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
        except Exception as e:
            print(f"❌ Error getting course by ID: {e}")
            return None

# Create a global instance
course_recommender = CourseRecommender()