
# app/routes/upload.py
from fastapi import APIRouter, UploadFile, File
from pathlib import Path
from app.services.pdf_service import extract_text_from_pdf
from app.database import documents_collection
import asyncio

router = APIRouter()
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

def _insert_doc(doc):  
    return documents_collection.insert_one(doc)

@router.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    if not file.filename.endswith(".pdf"):
        return {"error": "Only PDF files allowed"}

    path = UPLOAD_DIR / file.filename

    with open(path, "wb") as f:
        f.write(await file.read())

    text = extract_text_from_pdf(path)

    if not text.strip():
        return {"error": "No text extracted from PDF"}

    doc = {"filename": file.filename, "content": text}
    result = documents_collection.insert_one(doc)

    return {
        "document_id": str(result.inserted_id),
        "pages": text.count("Page ")
    }