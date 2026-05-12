from fastapi import APIRouter, HTTPException
from bson import ObjectId
from app.db import alerts_collection

router = APIRouter()


@router.get("/alerts")
def get_alerts():
    """Return all alerts, newest first."""
    data = []
    for doc in alerts_collection.find({}).sort("time", -1):
        doc["_id"] = str(doc["_id"])
        data.append(doc)
    return data


@router.delete("/alerts/all")
def delete_all_alerts():
    """Clear every alert from the collection."""
    result = alerts_collection.delete_many({})
    return {"success": True, "deletedCount": result.deleted_count}


@router.delete("/alerts/{alert_id}")
def delete_alert(alert_id: str):
    """Delete a single alert by its MongoDB ObjectId."""
    try:
        oid = ObjectId(alert_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid alert ID")

    result = alerts_collection.delete_one({"_id": oid})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Alert not found")

    return {"success": True}