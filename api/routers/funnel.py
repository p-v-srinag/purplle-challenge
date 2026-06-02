@router.get("/anomalies")
async def get_anomalies():
    # A simple threshold-based anomaly detector
    entries = sum(1 for e in event_database if e.event_type == "ENTRY")
    exits = sum(1 for e in event_database if e.event_type == "EXIT")
    current_occupancy = entries - exits
    
    anomalies = []
    
    # Rule 1: Fire Hazard / Overcrowding
    if current_occupancy > 50:
        anomalies.append({
            "type": "OVERCROWDING_WARNING",
            "description": f"Occupancy exceeded safe limit. Current: {current_occupancy}"
        })
        
    # Rule 2: Impossible state (more exits than entries)
    if current_occupancy < 0:
        anomalies.append({
            "type": "TRACKING_ERROR",
            "description": "System registered more exits than entries. Tracker requires reset."
        })
        
    return {"status": "ok", "anomalies_detected": len(anomalies), "alerts": anomalies}