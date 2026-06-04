from fastapi import APIRouter, HTTPException
import os
from api.routers.events import event_database
from core.pos_engine import calculate_conversion_funnel

router = APIRouter(tags=["Business Logic"])

@router.get("/stores/{store_id}/funnel")
async def get_conversion_funnel(store_id: str):
    # Updated to the clean filename used in the README
    pos_csv_path = os.path.join("data", "POS - sample transactionsb1e826f.csv")
    
    if not os.path.exists(pos_csv_path):
        raise HTTPException(
            status_code=404, 
            detail=f"POS dataset not found at {pos_csv_path}."
        )

    try:
        metrics = calculate_conversion_funnel(pos_csv_path, event_database)
        
        # If the specific store exists in the metrics, return just that store's data
        if "metrics" in metrics and store_id in metrics["metrics"]:
            return {
                "store_id": store_id,
                "status": "success",
                "metrics": metrics["metrics"][store_id]
            }
        # Otherwise return the full response or a waiting status
        return metrics
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal Logic Error: {str(e)}")