from fastapi import APIRouter, Form, HTTPException
from bson import ObjectId
from app.database import documents_collection, outputs_collection
from app.services.openai_service import generate_response
from app.utils.context_utils import get_context_slice

router = APIRouter()

@router.post("/learn-topic")
def learn_topic(
    document_id: str = Form(...),
    topic: str = Form(...),
    level: str = Form("beginner")
):
    # For topic learning, we don't necessarily need a document
    # We'll create a dummy context or use OpenAI directly
    try:
        # Try to get document if provided
        if document_id and document_id != "dummy":
            doc = documents_collection.find_one({"_id": ObjectId(document_id)})
            if doc:
                context, _ = get_context_slice(doc["content"])
                context_part = f"Use this context if relevant: {context}\n\n"
            else:
                context_part = ""
        else:
            context_part = ""
    except:
        context_part = ""
    
    prompt = f"""
    Teach the topic: {topic}
    Learner Level: {level}
    
    {context_part}
    Instructions:
    - Start with a simple explanation
    - Use headings and examples
    - Explain step-by-step
    - Keep it {level}-friendly
    - Use analogies where helpful
    - End with key takeaways
    """
    
    explanation = generate_response(prompt)
    
    # Save to database if we have a valid document_id
    if document_id and document_id != "dummy":
        outputs_collection.insert_one({
            "document_id": document_id,
            "feature": "topic_learning",
            "topic": topic,
            "level": level,
            "output": explanation
        })
    
    return {"explanation": explanation}