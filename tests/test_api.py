from fastapi.testclient import TestClient
from api.main import app

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy", "service": "Store Intelligence"}

def test_metrics_empty_state():
    # Test how the API handles being queried before any data arrives
    response = client.get("/metrics")
    assert response.status_code == 200
    data = response.json()
    assert "total_entries" in data
    assert "current_occupancy" in data

def test_ingest_idempotency():
    # Test that sending the exact same event twice doesn't crash the system
    payload = [{
        "event_type": "ENTRY",
        "timestamp": "2026-06-01T10:00:00Z",
        "person_id": "P_TEST_1",
        "zone": "ENTRANCE"
    }]
    # Send once
    res1 = client.post("/events/ingest", json=payload)
    assert res1.status_code == 200
    
    # Send twice (should handle gracefully based on our logic)
    res2 = client.post("/events/ingest", json=payload)
    assert res2.status_code == 200