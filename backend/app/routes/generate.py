from fastapi import APIRouter, Form
from bson import ObjectId
from app.database import documents_collection, outputs_collection
from app.services.prompt_builder import build_prompt
from app.services.openai_service import generate_response
from app.utils.context_utils import get_context_slice

router = APIRouter()

@router.post("/generate")
def generate(
    document_id: str = Form(...),
    feature: str = Form(...),
    level: str = Form(None),
    goal: str = Form(None)
):
    doc = documents_collection.find_one({"_id": ObjectId(document_id)})
    context, _ = get_context_slice(doc["content"])

    prompt = build_prompt(feature, context, level, goal)
    output = generate_response(prompt)

    outputs_collection.insert_one({
        "document_id": document_id,
        "feature": feature,
        "output": output
    })

    return {"result": output}