from fastapi import APIRouter, Form, HTTPException
from bson import ObjectId
from app.database import documents_collection, outputs_collection
from app.services.openai_service import generate_response
from app.utils.context_utils import get_context_slice

router = APIRouter()

@router.post("/notes")
def generate_notes(
    document_id: str = Form(...),
    depth: str = Form("detailed"),
    format_type: str = Form("exam"),
    topic: str = Form(None)
):
    doc = documents_collection.find_one({"_id": ObjectId(document_id)})

    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    context, _ = get_context_slice(doc["content"])

    topic_part = f"Focus only on the topic: {topic}." if topic else ""

    prompt = f"""
Use ONLY the following context to create study notes.
Do not add external information.

Context:
{context}

Instructions:
- Notes depth: {depth}
- Format: {format_type}
- Use headings, subheadings, and bullet points
- Highlight key terms
- Make it exam-oriented
{topic_part}
"""

    notes_output = generate_response(prompt)

    outputs_collection.insert_one({
        "document_id": document_id,
        "feature": "notes",
        "topic": topic,
        "depth": depth,
        "format": format_type,
        "output": notes_output
    })

    return {"notes": notes_output}
