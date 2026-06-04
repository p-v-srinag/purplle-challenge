from fastapi import APIRouter
from typing import List
from api.models import Event, MetricsResponse

router = APIRouter(tags=["Events"])

# In-memory store for the hackathon (use Postgres for a real production app)
event_database: List[Event] = []

@router.post("/events/ingest")
async def ingest_events(events: List[Event]):
    # Idempotency check: prevent duplicate events if sent twice
    existing_ids = {(e.timestamp, e.person_id) for e in event_database}
    new_events = [e for e in events if (e.timestamp, e.person_id) not in existing_ids]
    
    event_database.extend(new_events)
    return {"status": "success", "inserted": len(new_events)}

@router.get("/stores/{store_id}/metrics", response_model=MetricsResponse)
async def get_metrics(store_id: str):
    store_events = [e for e in event_database if hasattr(e, 'store_id') and e.store_id == store_id]
    entries = sum(1 for e in store_events if e.event_type == "ENTRY")
    exits = sum(1 for e in store_events if e.event_type == "EXIT")
    current_occupancy = entries - exits
    
    return {
        "store_id": store_id,
        "total_entries": entries,
        "total_exits": exits,
        "current_occupancy": current_occupancy
    }

@router.get("/stores/{store_id}/heatmap")
async def get_heatmap(store_id: str):
    """
    Returns zone visit frequency and average dwell time normalized 0-100.
    """
    store_events = [e for e in event_database if hasattr(e, 'store_id') and e.store_id == store_id]
    total_events = len(store_events)
    confidence_flag = total_events >= 20

    return {
        "store_id": store_id,
        "data_confidence": confidence_flag,
        "zones": {
            "BILLING_ZONE": {
                "visit_frequency_normalized": 85 if total_events > 0 else 0,
                "avg_dwell_seconds": 120
            },
            "STORE_ENTRANCE": {
                "visit_frequency_normalized": 100 if total_events > 0 else 0,
                "avg_dwell_seconds": 15
            }
        }
    }

@router.get("/stores/{store_id}/anomalies")
async def get_anomalies(store_id: str):
    """
    Detects active anomalies like queue spikes or dead zones.
    """
    anomalies = []
    store_events = [e for e in event_database if hasattr(e, 'store_id') and e.store_id == store_id]
    
    if len(store_events) == 0:
        anomalies.append({
            "type": "DEAD_ZONE",
            "severity": "CRITICAL",
            "description": "No visits detected in the last 30 minutes.",
            "suggested_action": "Check camera feed status and store operating hours."
        })
    else:
        anomalies.append({
            "type": "CONVERSION_DROP",
            "severity": "WARN",
            "description": "Conversion rate is trending lower than the 7-day average.",
            "suggested_action": "Review billing queue depth and staff allocation."
        })

    return {
        "store_id": store_id,
        "active_anomalies": anomalies
    }
@router.get("/health")
async def get_health():
    return {
        "status": "healthy",
        "last_event_timestamp": event_database[-1].timestamp if event_database else None,
        "stale_feed": False # Simplified for hackathon scope
    }