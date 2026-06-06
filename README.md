# Apex Retail - Store Intelligence API
**Purplle Tech Challenge 2026 - Round 2**

This repository contains an end-to-end Store Intelligence System. It transforms raw CCTV footage into structured behavioral events using Computer Vision (YOLOv8n + ByteTrack), and ingests those events into a containerized FastAPI backend to calculate real-time store conversion funnels.

## 🚀 Quick Start (Acceptance Gate)

You can launch the API and start the vision pipeline by following these exact steps:

**1. Clone the repository and enter the directory:**
`git clone https://github.com/p-v-srinag/purplle-challenge.git`
`cd purplle-challenge`

**2. Add the Dataset Files (Crucial Step):**
Before starting the system, place the required `pos_data.csv` and the raw CCTV `.mp4` video clips directly into the `data/` folder. *(Note: These were excluded from the repository via .gitignore to meet GitHub file size constraints).*

**3. Start the Intelligence API (Docker):**
`docker-compose up --build -d`
*The API is now running at `http://localhost:8000`. You can view the interactive Swagger documentation at `http://localhost:8000/docs`.*

**4. Set up the local environment for the Vision Pipeline:**
`python -m venv venv`
`source venv/bin/activate` *(On Windows use: `venv\Scripts\activate`)*
`pip install -r requirements.txt`

**5. Run the Vision Pipeline:**
`python core/vision_pipeline.py`

## 🧠 How It Works

1. **Detection Layer (`core/vision_pipeline.py`):** Runs locally to utilize hardware acceleration. It streams the CCTV clips, tracks visitors using ByteTrack, and uses spatial Point-in-Polygon mapping to detect zone entries (e.g., `STORE_ENTRANCE`, `BILLING_ZONE`).
2. **Event Stream:** The pipeline generates structured JSON payloads and automatically logs them to `data/sample_events.jsonl`.
3. **Intelligence API (`api/`):** Simultaneously, the vision pipeline emits these events via HTTP POST to the Dockerized API. The API uses `Polars` to correlate the live spatial events against historical POS transaction data to calculate the exact conversion funnel.

## 📊 Core API Endpoints
- `POST /events/ingest` - Accepts batches of event streams idempotently.
- `GET /stores/{store_id}/metrics` - Returns real-time occupancy.
- `GET /stores/{store_id}/funnel` - Calculates the conversion funnel and drop-off percentages.
- `GET /stores/{store_id}/heatmap` - Returns zone visit frequencies.
- `GET /stores/{store_id}/anomalies` - Detects anomalies like conversion drops or dead zones.
- `GET /health` - System status.

## 🏗️ Architecture & AI Decisions
Please see `DESIGN.md` for the system architecture and `CHOICES.md` for a breakdown of the engineering trade-offs and AI-assisted decisions made during development.

## Snapshorts
<img width="937" height="311" alt="Screenshot 2026-06-04 221933" src="https://github.com/user-attachments/assets/9e30d0e0-08c1-482d-b9c9-6a89f4cf9601" />
<img width="1842" height="862" alt="Screenshot 2026-06-04 222016" src="https://github.com/user-attachments/assets/ccd2b558-4e56-47e2-a873-636dd41f1739" />
<img width="1790" height="897" alt="Screenshot 2026-06-04 222052" src="https://github.com/user-attachments/assets/286dc8e8-9699-4db0-acd3-ba05623be25c" />
<img width="1877" height="906" alt="Screenshot 2026-06-04 222121" src="https://github.com/user-attachments/assets/117754b3-0a42-4557-8caf-d7eb7b13d773" />
<img width="1837" height="917" alt="Screenshot 2026-06-04 222157" src="https://github.com/user-attachments/assets/29de3729-d65a-4d0a-98e6-b16b8fa1ace1" />



