from fastapi import APIRouter, Form, HTTPException
from bson import ObjectId
from app.database import documents_collection, outputs_collection
from app.services.openai_service import generate_response
from app.utils.context_utils import get_context_slice

router = APIRouter()

@router.post("/quiz")
def generate_quiz(
    document_id: str = Form(...),
    topic: str = Form(None),
    num_questions: int = Form(5),
    difficulty: str = Form("medium")
):
    doc = documents_collection.find_one({"_id": ObjectId(document_id)})

    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    context, _ = get_context_slice(doc["content"])
    topic_part = f"Focus only on the topic: {topic}." if topic else ""

    prompt = f"""
Use ONLY the following context to generate a quiz.
Do not add external information.

Context:
{context}

Instructions:
- Create exactly {num_questions} MCQs
- Difficulty: {difficulty}
- Each question must have 4 options (A, B, C, D)
- First list ALL questions with their options
- Then provide answers separately
- Format exactly as shown below
{topic_part}

REQUIRED FORMAT:

QUESTIONS:
1. [Question text]
A) [Option A]
B) [Option B]
C) [Option C]
D) [Option D]

2. [Question text]
A) [Option A]
B) [Option B]
C) [Option C]
D) [Option D]

[Continue for all questions...]

ANSWERS:
1. [Correct letter] - [Brief explanation]
2. [Correct letter] - [Brief explanation]
[Continue for all answers...]
"""

    quiz_output = generate_response(prompt)

    outputs_collection.insert_one({
        "document_id": document_id,
        "feature": "quiz",
        "topic": topic,
        "difficulty": difficulty,
        "questions": num_questions,
        "output": quiz_output
    })

    return {"quiz": quiz_output}

# # app/routes/quiz.py - UPDATED MINIMAL VERSION
# # app/routes/quiz.py - FIXED VERSION
# from datetime import datetime
# from fastapi import APIRouter, Form, HTTPException
# from bson import ObjectId
# import json  # ADD THIS IMPORT
# from app.database import documents_collection, outputs_collection
# from app.services.openai_service import generate_quiz_from_document
# from app.utils.context_utils import get_context_slice

# router = APIRouter()

# @router.post("/quiz")
# async def generate_quiz(
#     document_id: str = Form(...),
#     topic: str = Form(None),
#     num_questions: int = Form(5),
#     difficulty: str = Form("medium")
# ):
#     """Legacy quiz endpoint - redirects to new system"""
#     try:
#         # Get document
#         doc = documents_collection.find_one({"_id": ObjectId(document_id)})
#         if not doc:
#             raise HTTPException(status_code=404, detail="Document not found")
        
#         # Use the new quiz generation system
#         quiz_data = generate_quiz_from_document(
#             document_content=doc.get("content", ""),
#             topic=topic,
#             num_questions=num_questions
#         )
        
#         # Add difficulty
#         quiz_data["difficulty"] = difficulty
        
#         # Save to database
#         outputs_collection.insert_one({
#             "document_id": document_id,
#             "feature": "quiz",
#             "topic": topic,
#             "difficulty": difficulty,
#             "questions": num_questions,
#             "output": json.dumps(quiz_data),  # NOW THIS WORKS
#             "quiz_data": quiz_data,
#             "created_at": datetime.datetime.now()
#         })
        
#         return {
#             "success": True,
#             "data": quiz_data,
#             "message": "Quiz generated successfully"
#         }
        
#     except Exception as e:
#         print(f"❌ Error in legacy quiz endpoint: {e}")
#         raise HTTPException(status_code=500, detail=str(e))