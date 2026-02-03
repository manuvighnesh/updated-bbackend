def document_schema(doc):
    return {
        "id": str(doc["_id"]),
        "filename": doc["filename"],
        "content": doc["content"]
    }