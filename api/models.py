from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class Event(BaseModel):
    event_type: str  # ENTRY, EXIT, ZONE_DWELL
    timestamp: datetime
    person_id: str
    zone: Optional[str] = None

class MetricsResponse(BaseModel):
    total_entries: int
    total_exits: int
    current_occupancy: int