import cv2
import numpy as np
import requests
from datetime import datetime
from ultralytics import YOLO

# --- CONFIGURATION ---
MODEL_WEIGHTS = "yolov8n.pt" 
# Change this to whichever camera you are currently testing
VIDEO_PATH = "../data/CAM 1.mp4"  
API_URL = "http://localhost:8000/events/ingest"

# --- ZONE DEFINITIONS ---
# Open your 'Brigade Road - Store layoutc5f5d56.xlsx' file. 
# It will have X, Y coordinates for different areas. 
# Replace these placeholder numbers with the actual coordinates from your file!
ZONES = {
    "BILLING_ZONE": np.array([[500, 200], [800, 200], [800, 600], [500, 600]], np.int32),
    "STORE_ENTRANCE": np.array([[10, 800], [400, 800], [400, 1000], [10, 1000]], np.int32)
}

def get_feet_coords(box):
    """Calculates the bottom-center of the bounding box (where the person's feet are)."""
    x_center = int((box[0] + box[2]) / 2)
    y_bottom = int(box[3])
    return (x_center, y_bottom)

def run_pipeline():
    print("[INFO] Loading AI Model...")
    model = YOLO(MODEL_WEIGHTS)
    
    cap = cv2.VideoCapture(VIDEO_PATH)
    if not cap.isOpened():
        print(f"[ERROR] Could not open video at {VIDEO_PATH}")
        return

    # Track which zone a person is currently in to prevent spamming the API
    # Dictionary format: { track_id: "CURRENT_ZONE" }
    person_states = {}
    
    print("[INFO] Starting Spatial Vision Pipeline...")
    while cap.isOpened():
        success, frame = cap.read()
        if not success:
            break

        # Run inference with BoT-SORT
        results = model.track(frame, persist=True, tracker="botsort.yaml", classes=[0], verbose=False)
        events_to_send = []
        
        # Draw Zones on the frame for visual debugging
        for zone_name, polygon in ZONES.items():
            cv2.polylines(frame, [polygon], isClosed=True, color=(0, 255, 255), thickness=2)
            cv2.putText(frame, zone_name, (polygon[0][0], polygon[0][1] - 10), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 2)

        if results[0].boxes.id is not None:
            boxes = results[0].boxes.xyxy.cpu().numpy()
            track_ids = results[0].boxes.id.int().cpu().tolist()
            
            for box, track_id in zip(boxes, track_ids):
                feet = get_feet_coords(box)
                
                # Draw a dot on the person's feet
                cv2.circle(frame, feet, radius=5, color=(0, 0, 255), thickness=-1)
                
                current_zone = None
                
                # Check which zone the feet are in
                for zone_name, polygon in ZONES.items():
                    # pointPolygonTest returns >= 0 if the point is inside or on the edge
                    if cv2.pointPolygonTest(polygon, feet, False) >= 0:
                        current_zone = zone_name
                        break
                
                # Logic: If they enter a NEW zone, trigger an event
                previous_zone = person_states.get(track_id)
                
                if current_zone != previous_zone:
                    person_states[track_id] = current_zone
                    
                    if current_zone is not None:
                        # They entered a defined zone
                        event_type = "ENTRY" if current_zone == "STORE_ENTRANCE" else "ZONE_DWELL"
                        
                        events_to_send.append({
                            "event_type": event_type,
                            "timestamp": datetime.utcnow().isoformat(),
                            "person_id": f"P_{track_id}",
                            "zone": current_zone
                        })
        
        # Batch send to API
        if events_to_send:
            try:
                requests.post(API_URL, json=events_to_send)
                print(f"[API] Logged movement for {len(events_to_send)} people.")
            except Exception as e:
                pass # Ignore connection errors during fast video processing

        # Display the output
        cv2.imshow("Purplle Store Intelligence - Camera Feed", frame)
        
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    run_pipeline()