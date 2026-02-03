# # app/routes/quiz_with_scoring.py - COMPLETE FIX
# from fastapi import APIRouter, Form, HTTPException
# from bson import ObjectId
# from datetime import datetime
# import json
# import random
# from app.database import documents_collection, outputs_collection, quiz_scores_collection, users_collection
# from app.services.openai_service import generate_response
# from app.utils.context_utils import get_context_slice

# router = APIRouter()

# @router.post("/interactive-quiz")
# def generate_interactive_quiz(
#     user_id: str = Form(...),
#     document_id: str = Form(...),
#     topic: str = Form(None),
#     num_questions: int = Form(5),
#     difficulty: str = Form("medium")
# ):
#     print(f"🎯 Generating interactive quiz for user {user_id}")
#     print(f"Document: {document_id}, Topic: {topic}, Questions: {num_questions}")
    
#     try:
#         # Get document if available
#         doc = None
#         if document_id and document_id != "dummy":
#             try:
#                 doc = documents_collection.find_one({"_id": ObjectId(document_id)})
#             except:
#                 doc = None
        
#         # Generate quiz using OpenAI service (which will use offline mode)
#         prompt = f"""
#         Create a quiz about {topic or 'the document'}.
#         Number of questions: {num_questions}
#         Difficulty: {difficulty}
#         Format: JSON with questions, options, correct answers, and explanations.
#         """
        
#         if doc and doc.get("content"):
#             prompt += f"\nDocument content: {doc.get('content', '')[:1000]}"
        
#         quiz_json = generate_response(prompt)
        
#         print(f"📄 Generated quiz JSON length: {len(quiz_json)}")
        
#         try:
#             # Parse the JSON response
#             quiz_data = json.loads(quiz_json)
            
#             # Ensure it has the right structure
#             if "questions" not in quiz_data:
#                 quiz_data["questions"] = quiz_data.get("quiz", {}).get("questions", [])
            
#             # Add missing fields if needed
#             quiz_data["quiz_id"] = f"quiz_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
#             quiz_data["user_id"] = user_id
#             quiz_data["document_id"] = document_id
#             quiz_data["generated_at"] = datetime.now().isoformat()
            
#         except json.JSONDecodeError:
#             print("⚠️ Could not parse JSON, creating default quiz")
#             # Create default quiz structure
#             quiz_data = create_default_quiz(topic, num_questions, difficulty, user_id, document_id)
        
#         # Save to database
#         result = outputs_collection.insert_one({
#             "document_id": document_id,
#             "user_id": user_id,
#             "feature": "interactive_quiz",
#             "topic": topic,
#             "difficulty": difficulty,
#             "questions": num_questions,
#             "output": json.dumps(quiz_data),
#             "quiz_data": quiz_data,
#             "created_at": datetime.now()
#         })
        
#         # Add database ID to response
#         quiz_data["_id"] = str(result.inserted_id)
        
#         print(f"✅ Quiz generated successfully with {len(quiz_data.get('questions', []))} questions")
#         return quiz_data
        
#     except Exception as e:
#         print(f"❌ Error generating quiz: {e}")
#         # Return a default quiz even if everything fails
#         return create_default_quiz(topic, num_questions, difficulty, user_id, document_id)

# def create_default_quiz(topic, num_questions, difficulty, user_id, document_id):
#     """Create a default quiz when everything else fails"""
#     questions = []
#     for i in range(min(num_questions, 5)):  # Max 5 questions
#         questions.append({
#             "id": i + 1,
#             "question": f"Question {i+1}: What is an important aspect of {topic or 'this topic'}?",
#             "options": [
#                 {"id": "A", "text": "Core concepts and applications"},
#                 {"id": "B", "text": "Historical background"},
#                 {"id": "C", "text": "Technical details"},
#                 {"id": "D", "text": "Theoretical frameworks"}
#             ],
#             "correct_answer": "A",
#             "explanation": f"This is the correct answer based on {topic or 'the topic'}."
#         })
    
#     return {
#         "title": f"Quiz: {topic or 'General Knowledge'}",
#         "difficulty": difficulty,
#         "questions": questions,
#         "quiz_id": f"default_quiz_{random.randint(1000, 9999)}",
#         "user_id": user_id,
#         "document_id": document_id,
#         "generated_at": datetime.now().isoformat(),
#         "note": "Default quiz - check API configuration"
#     }

# @router.post("/submit-quiz")
# def submit_quiz(
#     user_id: str = Form(...),
#     quiz_id: str = Form(...),
#     user_answers: str = Form(...),
#     time_taken: int = Form(...)
# ):
#     try:
#         user_answers_dict = json.loads(user_answers)
        
#         # Get the quiz from outputs collection
#         quiz_output = outputs_collection.find_one({"_id": ObjectId(quiz_id)})
#         if not quiz_output:
#             # Try to find by quiz_data.quiz_id
#             quiz_output = outputs_collection.find_one({"quiz_data.quiz_id": quiz_id})
        
#         if not quiz_output:
#             raise HTTPException(status_code=404, detail="Quiz not found")
        
#         # Get quiz data
#         quiz_data = quiz_output.get("quiz_data", {})
#         questions = quiz_data.get("questions", [])
        
#         # Calculate score
#         score = 0
#         max_score = len(questions)
#         incorrect_questions = []
        
#         for i, question in enumerate(questions):
#             q_id = str(question.get("id", i + 1))
#             correct_answer = question.get("correct_answer", "")
#             user_answer = user_answers_dict.get(q_id, user_answers_dict.get(str(i), ""))
            
#             if user_answer and user_answer.upper() == correct_answer.upper():
#                 score += 1
#             else:
#                 incorrect_questions.append({
#                     "question_id": q_id,
#                     "question": question.get("question", ""),
#                     "user_answer": user_answer,
#                     "correct_answer": correct_answer,
#                     "explanation": question.get("explanation", "")
#                 })
        
#         percentage = (score / max_score) * 100 if max_score > 0 else 0
        
#         # Save score
#         quiz_score_doc = {
#             "user_id": user_id,
#             "quiz_id": quiz_id,
#             "document_id": quiz_output.get("document_id"),
#             "topic": quiz_output.get("topic", ""),
#             "score": score,
#             "max_score": max_score,
#             "percentage": percentage,
#             "time_taken": time_taken,
#             "difficulty": quiz_output.get("difficulty", "medium"),
#             "user_answers": user_answers_dict,
#             "incorrect_questions": incorrect_questions,
#             "submitted_at": datetime.now()
#         }
        
#         result = quiz_scores_collection.insert_one(quiz_score_doc)
        
#         # Update user points
#         points_earned = int(percentage / 10)
#         users_collection.update_one(
#             {"_id": ObjectId(user_id)},
#             {"$inc": {"points": points_earned}}
#         )
        
#         return {
#             "score_id": str(result.inserted_id),
#             "score": score,
#             "max_score": max_score,
#             "percentage": round(percentage, 2),
#             "points_earned": points_earned,
#             "feedback": get_feedback(percentage),
#             "incorrect_questions": incorrect_questions,
#             "total_questions": max_score
#         }
        
#     except Exception as e:
#         raise HTTPException(status_code=400, detail=str(e))

# def get_feedback(percentage):
#     if percentage >= 90: return "Excellent! 🎉"
#     if percentage >= 70: return "Good job! 👍"
#     if percentage >= 50: return "Not bad! Keep practicing."
#     return "Keep studying! 📚"

# app/routes/quiz_with_scoring.py - COMPLETE FIX
from fastapi import APIRouter, Form, HTTPException, Request
from bson import ObjectId
from datetime import datetime
import json
import random
from app.database import documents_collection, outputs_collection, quiz_scores_collection, users_collection
from app.services.openai_service import generate_response, generate_quiz_from_document
from app.utils.context_utils import get_context_slice

router = APIRouter()

@router.post("/interactive-quiz")
def generate_interactive_quiz(
    request: Request,
    user_id: str = Form(...),
    document_id: str = Form(...),
    topic: str = Form(None),
    num_questions: int = Form(5),
    difficulty: str = Form("medium")
):
    print(f"🎯 Generating interactive quiz for user {user_id}")
    print(f"Document: {document_id}, Topic: {topic}, Questions: {num_questions}")
    
    try:
        # Get document content if available
        document_content = ""
        doc = None
        
        if document_id and document_id != "dummy":
            try:
                doc = documents_collection.find_one({"_id": ObjectId(document_id)})
                if doc and doc.get("content"):
                    document_content = doc.get("content", "")
                    print(f"📄 Using document content, length: {len(document_content)}")
            except Exception as e:
                print(f"⚠️ Could not fetch document: {e}")
                doc = None
        
        # If we have document content, use the OpenAI service to generate quiz
        if document_content and len(document_content) > 100:
            print("📚 Using document content for quiz generation")
            quiz_data = generate_quiz_from_document(document_content, topic, num_questions)
        else:
            print("📝 No document content, creating topic-based quiz")
            # Use the topic to generate quiz
            if topic:
                prompt = f"""Generate a {difficulty} level quiz about {topic}.
                
                Create exactly {num_questions} multiple-choice questions.
                
                Return ONLY a JSON object (no markdown, no extra text) with this EXACT structure:
                {{
                  "title": "Quiz about {topic}",
                  "difficulty": "{difficulty}",
                  "questions": [
                    {{
                      "id": 1,
                      "question": "Question text here?",
                      "options": [
                        {{"id": "A", "text": "First option"}},
                        {{"id": "B", "text": "Second option"}},
                        {{"id": "C", "text": "Third option"}},
                        {{"id": "D", "text": "Fourth option"}}
                      ],
                      "correct_answer": "A",
                      "explanation": "Why this is correct"
                    }}
                  ]
                }}
                
                IMPORTANT: Return ONLY the JSON, nothing else."""
                
                quiz_json = generate_response(prompt, response_format="json")
                quiz_data = json.loads(quiz_json)
            else:
                # Create default quiz
                quiz_data = create_default_quiz(topic, num_questions, difficulty, user_id, document_id)
        
        # Add metadata
        quiz_data["quiz_id"] = f"quiz_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{random.randint(1000, 9999)}"
        quiz_data["user_id"] = user_id
        quiz_data["document_id"] = document_id
        quiz_data["generated_at"] = datetime.now().isoformat()
        
        # Ensure all questions have proper IDs and structure
        for i, question in enumerate(quiz_data.get("questions", [])):
            question["id"] = i + 1
            
            # Ensure options have proper structure
            for j, option in enumerate(question.get("options", [])):
                if isinstance(option, str):
                    option_id = chr(65 + j)  # A, B, C, D
                    question["options"][j] = {"id": option_id, "text": option}
                elif isinstance(option, dict):
                    if "id" not in option:
                        option["id"] = chr(65 + j)
        
        # Save to database
        result = outputs_collection.insert_one({
            "document_id": document_id,
            "user_id": user_id,
            "feature": "interactive_quiz",
            "topic": topic,
            "difficulty": difficulty,
            "questions": num_questions,
            "output": json.dumps(quiz_data),
            "quiz_data": quiz_data,
            "created_at": datetime.now()
        })
        
        # Add database ID to response
        quiz_data["db_id"] = str(result.inserted_id)
        
        print(f"✅ Quiz generated successfully with {len(quiz_data.get('questions', []))} questions")
        return quiz_data
        
    except Exception as e:
        print(f"❌ Error generating quiz: {str(e)}")
        import traceback
        traceback.print_exc()
        # Return a default quiz even if everything fails
        return create_default_quiz(topic, num_questions, difficulty, user_id, document_id)

def create_default_quiz(topic, num_questions, difficulty, user_id, document_id):
    """Create a default quiz when everything else fails"""
    topic_text = topic or "General Knowledge"
    
    # Sample questions based on topic
    sample_questions = [
        {
            "question": f"What is the primary focus of {topic_text}?",
            "options": [
                {"id": "A", "text": "Understanding core concepts and their practical applications"},
                {"id": "B", "text": "Memorizing historical facts and dates"},
                {"id": "C", "text": "Learning technical terminology only"},
                {"id": "D", "text": "Following strict rules without understanding"}
            ],
            "correct_answer": "A",
            "explanation": "The primary focus is understanding concepts and applying them."
        },
        {
            "question": f"Which learning method is most effective for mastering {topic_text}?",
            "options": [
                {"id": "A", "text": "Active practice and real-world application"},
                {"id": "B", "text": "Passive reading without engagement"},
                {"id": "C", "text": "Cramming right before assessments"},
                {"id": "D", "text": "Avoiding practical examples"}
            ],
            "correct_answer": "A",
            "explanation": "Active practice leads to better understanding and retention."
        },
        {
            "question": f"What distinguishes expert knowledge in {topic_text} from beginner knowledge?",
            "options": [
                {"id": "A", "text": "Ability to solve complex, real-world problems"},
                {"id": "B", "text": "Memorizing more definitions and facts"},
                {"id": "C", "text": "Using more technical jargon"},
                {"id": "D", "text": "Knowing all historical developments"}
            ],
            "correct_answer": "A",
            "explanation": "Experts can apply knowledge to solve complex problems."
        },
        {
            "question": f"How should concepts in {topic_text} be approached for better understanding?",
            "options": [
                {"id": "A", "text": "As interconnected ideas forming a complete system"},
                {"id": "B", "text": "As isolated facts to be memorized separately"},
                {"id": "C", "text": "As theoretical abstractions without practical use"},
                {"id": "D", "text": "As fixed rules that never change"}
            ],
            "correct_answer": "A",
            "explanation": "Understanding how concepts connect leads to deeper knowledge."
        },
        {
            "question": f"What role does continuous learning play in {topic_text}?",
            "options": [
                {"id": "A", "text": "Essential for staying current and deepening understanding"},
                {"id": "B", "text": "Unnecessary once basics are learned"},
                {"id": "C", "text": "Only important for academic researchers"},
                {"id": "D", "text": "A waste of time for practical applications"}
            ],
            "correct_answer": "A",
            "explanation": "Continuous learning is essential in evolving fields."
        }
    ]
    
    # Create questions list
    questions = []
    for i in range(min(num_questions, 5)):
        q_data = sample_questions[i % len(sample_questions)].copy()
        q_data["id"] = i + 1
        questions.append(q_data)
    
    return {
        "title": f"Quiz: {topic_text}",
        "difficulty": difficulty,
        "questions": questions,
        "quiz_id": f"default_quiz_{random.randint(1000, 9999)}",
        "user_id": user_id,
        "document_id": document_id,
        "generated_at": datetime.now().isoformat(),
        "note": "Sample quiz - for demonstration purposes"
    }

@router.post("/submit-quiz")
def submit_quiz(
    user_id: str = Form(...),
    quiz_id: str = Form(...),
    user_answers: str = Form(...),
    time_taken: int = Form(...)
):
    try:
        user_answers_dict = json.loads(user_answers)
        print(f"📊 Submitting quiz {quiz_id} for user {user_id}")
        print(f"Answers: {user_answers_dict}")
        
        # Try to find quiz by different possible IDs
        quiz_output = None
        
        # Try by _id first
        try:
            quiz_output = outputs_collection.find_one({"_id": ObjectId(quiz_id)})
        except:
            pass
        
        # Try by quiz_data.quiz_id
        if not quiz_output:
            quiz_output = outputs_collection.find_one({"quiz_data.quiz_id": quiz_id})
        
        # Try by db_id in quiz_data
        if not quiz_output:
            quiz_output = outputs_collection.find_one({"quiz_data.db_id": quiz_id})
        
        if not quiz_output:
            print(f"❌ Quiz not found with ID: {quiz_id}")
            raise HTTPException(status_code=404, detail="Quiz not found")
        
        # Get quiz data
        quiz_data = quiz_output.get("quiz_data", {})
        questions = quiz_data.get("questions", [])
        
        # Calculate score
        score = 0
        max_score = len(questions)
        incorrect_questions = []
        
        print(f"🔍 Processing {len(questions)} questions")
        
        for i, question in enumerate(questions):
            q_id = str(question.get("id", i + 1))
            correct_answer = question.get("correct_answer", "")
            user_answer = user_answers_dict.get(q_id, user_answers_dict.get(str(i), ""))
            
            # Clean up answer (remove spaces, make uppercase)
            if user_answer:
                user_answer = user_answer.strip().upper()
            if correct_answer:
                correct_answer = correct_answer.strip().upper()
            
            print(f"Q{q_id}: User answered '{user_answer}', correct is '{correct_answer}'")
            
            if user_answer and user_answer == correct_answer:
                score += 1
                print(f"  ✅ Correct")
            else:
                incorrect_questions.append({
                    "question_id": q_id,
                    "question": question.get("question", ""),
                    "user_answer": user_answer,
                    "correct_answer": correct_answer,
                    "explanation": question.get("explanation", "No explanation provided")
                })
                print(f"  ❌ Incorrect")
        
        percentage = (score / max_score) * 100 if max_score > 0 else 0
        
        print(f"📈 Score: {score}/{max_score} ({percentage:.1f}%)")
        
        # Save score
        quiz_score_doc = {
            "user_id": user_id,
            "quiz_id": quiz_id,
            "document_id": quiz_output.get("document_id"),
            "topic": quiz_output.get("topic", ""),
            "score": score,
            "max_score": max_score,
            "percentage": percentage,
            "time_taken": time_taken,
            "difficulty": quiz_output.get("difficulty", "medium"),
            "user_answers": user_answers_dict,
            "incorrect_questions": incorrect_questions,
            "submitted_at": datetime.now()
        }
        
        result = quiz_scores_collection.insert_one(quiz_score_doc)
        
        # Update user points (10 points per correct question)
        points_earned = score * 10
        users_collection.update_one(
            {"_id": ObjectId(user_id)},
            {"$inc": {"points": points_earned}}
        )
        
        return {
            "score_id": str(result.inserted_id),
            "score": score,
            "max_score": max_score,
            "percentage": round(percentage, 2),
            "points_earned": points_earned,
            "feedback": get_feedback(percentage),
            "incorrect_questions": incorrect_questions,
            "total_questions": max_score,
            "correct_count": score
        }
        
    except Exception as e:
        print(f"❌ Error submitting quiz: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=400, detail=str(e))

def get_feedback(percentage):
    if percentage >= 90: return "Excellent! 🎉 Master level performance!"
    if percentage >= 70: return "Good job! 👍 Solid understanding."
    if percentage >= 50: return "Not bad! Keep practicing and reviewing."
    return "Keep studying! 📚 Review the concepts and try again."

@router.get("/quiz-scores/{user_id}")
def get_user_quiz_scores(user_id: str):
    """Get all quiz scores for a user"""
    try:
        scores = list(quiz_scores_collection.find(
            {"user_id": user_id},
            sort=[("submitted_at", -1)]
        ))
        
        for score in scores:
            score["_id"] = str(score["_id"])
        
        return {
            "user_id": user_id,
            "total_quizzes": len(scores),
            "average_score": sum(s.get("percentage", 0) for s in scores) / len(scores) if scores else 0,
            "scores": scores
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))