import cv2
import numpy as np
import requests
from datetime import datetime
import json
import os
from ultralytics import YOLO

MODEL_WEIGHTS = "yolov8n.pt"
API_URL = "http://localhost:8000/events/ingest"
JSONL_OUTPUT_PATH = "../data/sample_events.jsonl"

STORES_CONFIG = {
    "Store_1": {
        "cameras": {
            "CAM_3_ENTRY": {
                "path": "../data/Store 1/CAM 3 - entry.mp4",
                "zones": {
                    "STORE_ENTRANCE": np.array([[904, 798], [1150, 513], [1174, 495], [1302, 327]], np.int32)
                }
            },
            "CAM_5_BILLING": {
                "path": "../data/Store 1/CAM 5 - billing.mp4",
                "zones": {
                    "BILLING_ZONE": np.array([[771, 732], [223, 763], [510, 235], [510, 235], [758, 259]], np.int32)
                }
            }
        }
    },
    "Store_2": {
        "cameras": {
            "ENTRY_1": {
                "path": "../data/Store 2/entry 1.mp4",
                "zones": {
                    "STORE_ENTRANCE": np.array([[671, 613], [311, 652], [480, 639], [517, 641]], np.int32)
                }
            },
            "BILLING_AREA": {
                "path": "../data/Store 2/billing_area.mp4",
                "zones": {
                    "BILLING_ZONE": np.array([[670, 529], [713, 785], [349, 470], [318, 784]], np.int32)
                }
            }
        }
    }
}

def get_feet_coords(box):
    x_center = int((box[0] + box[2]) / 2)
    y_bottom = int(box[3])
    return (x_center, y_bottom)

def log_to_jsonl(events, filename=JSONL_OUTPUT_PATH):
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    with open(filename, "a") as f:
        for event in events:
            f.write(json.dumps(event) + "\n")

def process_camera(model, store_id, camera_id, camera_data):
    video_path = camera_data["path"]
    zones = camera_data["zones"]
    
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        return

    person_states = {}

    while cap.isOpened():
        success, frame = cap.read()
        if not success:
            break

        results = model.track(frame, persist=True, tracker="bytetrack.yaml", classes=[0], verbose=False)
        events_to_send = []

        for zone_name, polygon in zones.items():
            cv2.polylines(frame, [polygon], isClosed=True, color=(0, 255, 255), thickness=2)
            cv2.putText(frame, zone_name, (polygon[0][0], polygon[0][1] - 10), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 2)

        if results[0].boxes.id is not None:
            boxes = results[0].boxes.xyxy.cpu().numpy()
            track_ids = results[0].boxes.id.int().cpu().tolist()

            for box, track_id in zip(boxes, track_ids):
                feet = get_feet_coords(box)
                cv2.circle(frame, feet, radius=5, color=(0, 0, 255), thickness=-1)
                
                current_zone = None
                for zone_name, polygon in zones.items():
                    if cv2.pointPolygonTest(polygon, feet, False) >= 0:
                        current_zone = zone_name
                        break

                previous_zone = person_states.get(track_id)
                
                if current_zone != previous_zone:
                    person_states[track_id] = current_zone
                    
                    if current_zone is not None:
                        event_type = "ENTRY" if current_zone == "STORE_ENTRANCE" else "ZONE_DWELL"
                        events_to_send.append({
                            "store_id": store_id,
                            "camera_id": camera_id,
                            "event_type": event_type,
                            "timestamp": datetime.utcnow().isoformat(),
                            "person_id": f"{store_id}_P_{track_id}",
                            "zone": current_zone
                        })

        if events_to_send:
            log_to_jsonl(events_to_send)
            try:
                requests.post(API_URL, json=events_to_send, timeout=1)
            except requests.exceptions.RequestException:
                pass

        cv2.imshow(f"Processing: {store_id} - {camera_id}", frame)
        
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()

def run_pipeline():
    model = YOLO(MODEL_WEIGHTS)
    
    for store_id, store_data in STORES_CONFIG.items():
        for camera_id, camera_data in store_data["cameras"].items():
            process_camera(model, store_id, camera_id, camera_data)

if __name__ == "__main__":
    run_pipeline()