from fastapi import APIRouter, Form, HTTPException
from bson import ObjectId
from app.database import documents_collection, outputs_collection
from app.services.openai_service import generate_response
from app.utils.context_utils import get_context_slice

router = APIRouter()

@router.post("/summary")
def generate_summary(
    document_id: str = Form(...),
    style: str = Form("concise"),
    target: str = Form("revision")
):
    doc = documents_collection.find_one({"_id": ObjectId(document_id)})

    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    context, _ = get_context_slice(doc["content"])

    prompt = f"""
Use ONLY the context below to create a summary.

Context:
{context}

Instructions:
- Summary style: {style}
- Purpose: {target}
- Use bullet points
- Keep it structured and exam-ready
- Do not hallucinate missing information
"""

    summary_output = generate_response(prompt)

    outputs_collection.insert_one({
        "document_id": document_id,
        "feature": "summary",
        "style": style,
        "target": target,
        "output": summary_output
    })

    return {"summary": summary_output}