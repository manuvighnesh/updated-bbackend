from fastapi import APIRouter, Form, HTTPException
from bson import ObjectId
from app.database import documents_collection, outputs_collection
from app.services.openai_service import generate_response
from app.utils.context_utils import get_context_slice

router = APIRouter()

@router.post("/flashcards")
def generate_flashcards(
    document_id: str = Form(...),
    topic: str = Form(None),
    count: int = Form(10),
    difficulty: str = Form("medium")
):
    doc = documents_collection.find_one({"_id": ObjectId(document_id)})

    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    context, _ = get_context_slice(doc["content"])

    topic_part = f"Focus only on the topic: {topic}." if topic else ""

    prompt = f"""
Use ONLY the following context to generate flashcards.
If information is missing, do not invent answers.

Context:
{context}

Instructions:
- Generate exactly {count} flashcards
- Difficulty level: {difficulty}
- First list ALL questions
- Then list ALL answers
- Keep answers concise and exam-friendly
{topic_part}

REQUIRED FORMAT:

QUESTIONS:
1. [Question 1]
2. [Question 2]
3. [Question 3]
[Continue for all questions...]

ANSWERS:
1. [Answer 1]
2. [Answer 2]
3. [Answer 3]
[Continue for all answers...]
"""

    flashcards_text = generate_response(prompt)

    outputs_collection.insert_one({
        "document_id": document_id,
        "feature": "flashcards",
        "topic": topic,
        "difficulty": difficulty,
        "count": count,
        "output": flashcards_text
    })

    return {
        "flashcards": flashcards_text
    }