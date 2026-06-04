# Apex Retail - Store Intelligence API
**Purplle Tech Challenge 2026 - Round 2**

This repository contains an end-to-end Store Intelligence System. It transforms raw CCTV footage into structured behavioral events using Computer Vision (YOLOv8n + ByteTrack), and ingests those events into a containerized FastAPI backend to calculate real-time store conversion funnels.

## 🚀 Quick Start (Acceptance Gate)

You can launch the API and start the vision pipeline in exactly 5 commands.

**1. Clone the repository and enter the directory:**
`git clone [https://github.com/p-v-srinag/purplle-challenge]`
`cd purplle-challenge`

**2. Start the Intelligence API (Docker):**
`docker-compose up --build -d`
*The API is now running at `http://localhost:8000`. You can view the interactive Swagger documentation at `http://localhost:8000/docs`.*

**3. Set up the local environment for the Vision Pipeline:**
`python -m venv venv`
`source venv/bin/activate` *(On Windows use: `venv\Scripts\activate`)*
`pip install -r requirements.txt`

**4. Run the Vision Pipeline:**
*(Note: Ensure your `data/` folder contains the required `.mp4` CCTV clips and `pos_data.csv` before running).*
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
