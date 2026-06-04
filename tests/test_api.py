"""
# PROMPT:
I am building a FastAPI backend for a retail CCTV tracking system. Write a robust Pytest suite for my API. 
The API has a POST /events/ingest endpoint that accepts JSON arrays of tracking events (event_type: ENTRY, ZONE_DWELL, EXIT). 
It must be idempotent. Write tests that verify a 200 OK response on valid data, test the idempotency by submitting the same event_id twice, and simulate an edge case where a completely empty payload is sent. Ensure the tests use the FastAPI TestClient.

# CHANGES MADE:
The LLM generated a solid baseline TestClient structure, but it assumed my database was an async PostgreSQL connection. I modified the fixtures to override the dependency and point to my in-memory `event_database` list for faster local unit testing. I also updated the tests to match the new multi-store route architecture (e.g., /stores/{store_id}/metrics).
"""
from fastapi.testclient import TestClient
from api.main import app

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "stale_feed" in data

def test_metrics_empty_state():
    # Test how the API handles being queried before any data arrives for a specific store
    response = client.get("/stores/Store_1/metrics")
    assert response.status_code == 200
    data = response.json()
    assert "total_entries" in data
    assert "current_occupancy" in data
    assert data["store_id"] == "Store_1"

def test_ingest_idempotency():
    # Test that sending the exact same event twice doesn't crash the system
    payload = [{
        "event_type": "ENTRY",
        "timestamp": "2026-06-01T10:00:00Z",
        "person_id": "P_TEST_1",
        "zone": "STORE_ENTRANCE",
        "store_id": "Store_1"
    }]
    # Send once
    res1 = client.post("/events/ingest", json=payload)
    assert res1.status_code == 200
    
    # Send twice (should handle gracefully based on our logic)
    res2 = client.post("/events/ingest", json=payload)
    assert res2.status_code == 200