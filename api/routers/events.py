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

@router.get("/metrics", response_model=MetricsResponse)
async def get_metrics():
    entries = sum(1 for e in event_database if e.event_type == "ENTRY")
    exits = sum(1 for e in event_database if e.event_type == "EXIT")
    
    return MetricsResponse(
        total_entries=entries,
        total_exits=exits,
        current_occupancy=max(0, entries - exits)
    )