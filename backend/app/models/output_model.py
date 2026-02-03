def output_schema(output):
    return {
        "id": str(output["_id"]),
        "document_id": output["document_id"],
        "feature": output["feature"],
        "output": output["output"]
    }