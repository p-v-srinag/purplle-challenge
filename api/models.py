from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class Event(BaseModel):
    store_id: str       
    camera_id: str       
    event_type: str      
    timestamp: datetime
    person_id: str
    zone: Optional[str] = None

class MetricsResponse(BaseModel):
    store_id: str
    total_entries: int
    total_exits: int
    current_occupancy: int