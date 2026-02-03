# app/routes/history.py - COMPLETE NEW FILE
from fastapi import APIRouter, HTTPException
from bson import ObjectId
from app.database import documents_collection, outputs_collection
import time

router = APIRouter()

def document_schema(doc):
    return {
        "id": str(doc["_id"]),
        "filename": doc.get("filename", "Unknown"),
        "content": doc.get("content", "")[:100] + "...",
        "upload_time": doc.get("upload_time", time.time()),
        "size": doc.get("size", 0)
    }

def output_schema(output):
    return {
        "id": str(output["_id"]),
        "document_id": output.get("document_id", ""),
        "feature": output.get("feature", "unknown"),
        "topic": output.get("topic", ""),
        "difficulty": output.get("difficulty", ""),
        "output": output.get("output", "")[:200] + "..." if output.get("output", "") else "",
        "full_output": output.get("output", ""),
        "created_at": output.get("created_at", time.time())
    }

@router.get("/user-history/{user_id}")
def get_user_history(user_id: str):
    """
    Get all learning activities for a user
    """
    try:
        # Get user's documents (uploaded PDFs)
        user_documents = list(documents_collection.find().sort("upload_time", -1).limit(50))
        
        # Get all outputs (generated content)
        user_outputs = list(outputs_collection.find().sort("created_at", -1).limit(100))
        
        return {
            "documents": [document_schema(doc) for doc in user_documents],
            "outputs": [output_schema(output) for output in user_outputs],
            "total_documents": len(user_documents),
            "total_activities": len(user_outputs)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/document-history/{document_id}")
def get_document_history(document_id: str):
    """
    Get all activities for a specific document
    """
    try:
        # Get the document
        document = documents_collection.find_one({"_id": ObjectId(document_id)})
        if not document:
            raise HTTPException(status_code=404, detail="Document not found")
        
        # Get all outputs for this document
        outputs = list(outputs_collection.find({"document_id": document_id}).sort("created_at", -1))
        
        return {
            "document": document_schema(document),
            "activities": [output_schema(output) for output in outputs],
            "total_activities": len(outputs)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/recent-activities")
def get_recent_activities(limit: int = 20):
    """
    Get recent learning activities
    """
    try:
        outputs = list(outputs_collection.find().sort("created_at", -1).limit(limit))
        
        # Get document info for each output
        activities = []
        for output in outputs:
            activity = output_schema(output)
            
            # Try to get document name
            doc_id = output.get("document_id")
            if doc_id and doc_id != "dummy_topic_learning_id":
                try:
                    doc = documents_collection.find_one({"_id": ObjectId(doc_id)})
                    if doc:
                        activity["document_name"] = doc.get("filename", "Unknown Document")
                    else:
                        activity["document_name"] = "Unknown Document"
                except:
                    activity["document_name"] = "Unknown Document"
            else:
                activity["document_name"] = "Topic Learning"
            
            activities.append(activity)
        
        return {"recent_activities": activities}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/activity/{activity_id}")
def get_activity_details(activity_id: str):
    """
    Get details of a specific activity
    """
    try:
        output = outputs_collection.find_one({"_id": ObjectId(activity_id)})
        if not output:
            raise HTTPException(status_code=404, detail="Activity not found")
        
        # Get document info if available
        document_info = {}
        doc_id = output.get("document_id")
        if doc_id and doc_id != "dummy_topic_learning_id":
            try:
                doc = documents_collection.find_one({"_id": ObjectId(doc_id)})
                if doc:
                    document_info = {
                        "id": str(doc["_id"]),
                        "filename": doc.get("filename", "Unknown"),
                        "upload_time": doc.get("upload_time", time.time())
                    }
            except:
                pass
            
        return {
            "activity": output_schema(output),
            "document": document_info
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))