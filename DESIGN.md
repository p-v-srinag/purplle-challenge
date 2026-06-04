# System Architecture & Design

## Overview
The Apex Retail Store Intelligence System is designed as a decoupled, asynchronous microservice architecture. It bridges the gap between unstructured offline video data and structured online-style analytics. The system is split into two primary domains: a local edge-compute Vision Producer and a containerized Intelligence API.

## Data Flow
1. **Detection Layer (Edge):** Raw CCTV feeds are processed sequentially using YOLOv8n and ByteTrack. Instead of processing full videos into memory, the script streams frames, extracts bounding box coordinates, and uses point-in-polygon spatial algorithms to determine zone mapping. 
2. **Event Stream (Ingest):** The pipeline emits lightweight JSON payloads containing `visitor_id`, `store_id`, `zone`, and `timestamp`.
3. **Intelligence API (Cloud/Server):** A FastAPI service receives these high-throughput batches idempotently. It stores the live stream in memory and correlates it against historical CSV POS data using Polars for high-speed conversion funnel calculations.

## AI-Assisted Decisions
As per the hackathon policy, LLMs (Claude 3.5 Sonnet & Gemini) were leveraged heavily to accelerate architectural prototyping. 

1. **Test Generation & Dependency Mocking:** I initially used an LLM to scaffold the `pytest` suite for the FastAPI endpoints. The AI generated a solid baseline using `TestClient`. However, it assumed a persistent PostgreSQL database connection. I overrode the AI's suggestion, rewriting the test fixtures to point to my in-memory `event_database` list to ensure the CI/CD pipeline and Docker builds remained completely self-contained and fast.
2. **Spatial Analytics vs. Vision Language Models (VLMs):** I explored using a VLM (like GPT-4o) to classify which store zone a customer was standing in by feeding it frames every 5 seconds. The AI correctly identified the zones, but the latency was too high for a 15fps video stream. I explicitly chose to discard the VLM approach in favor of hard-coded spatial arrays (Point Polygon Test via OpenCV) because it provided 100x faster execution without external API costs, maximizing the system's real-time capabilities.
3. **Anomaly Logic:** I used an LLM to generate the baseline anomaly detection heuristics for the `/anomalies` endpoint, specifically querying it for standard retail operational thresholds (e.g., classifying a 30-minute period with zero entries as a CRITICAL dead zone). I fully implemented these thresholds in the final Python logic.