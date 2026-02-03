from fastapi import APIRouter, Form
from bson import ObjectId
from app.database import documents_collection, outputs_collection
from app.services.openai_service import generate_response
from app.utils.context_utils import get_context_slice

router = APIRouter()

@router.post("/qa")
def question_answer(
    document_id: str = Form(...),
    question: str = Form(...)
):
    doc = documents_collection.find_one({"_id": ObjectId(document_id)})

    context, _ = get_context_slice(doc["content"])

    prompt = f"""
Answer the question using ONLY the context below.
If the answer is not present, say:
"I don't have that information in the provided material."

Context:
{context}

Question:
{question}
"""

    answer = generate_response(prompt)

    outputs_collection.insert_one({
        "document_id": document_id,
        "feature": "qa",
        "output": answer
    })

    return {"answer": answer}