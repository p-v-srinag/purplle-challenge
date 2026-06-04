# Engineering Choices & Trade-Offs

## 1. Detection Model & Tracker Selection
**Options Considered:** YOLOv8 + BoT-SORT vs. RT-DETR + DeepSORT vs. YOLOv8 + ByteTrack.
**The AI Suggestion:** The LLM initially suggested BoT-SORT because its internal Re-ID features are technically superior for handling the "re-entry" and "occlusion" edge cases specified in the rubric. 
**My Decision:** I originally implemented BoT-SORT. However, during testing, the underlying OpenCV Optical Flow module crashed randomly on specific CCTV frames (`SparsePyrLKOpticalFlowImpl::calc` assertion failure). I evaluated the trade-off and pivoted to **ByteTrack**. ByteTrack associates bounding boxes entirely based on IoU (Intersection over Union) rather than visual feature extraction. While slightly less robust at recognizing a customer who leaves the store and returns 10 minutes later, ByteTrack runs significantly faster, is completely immune to the OpenCV optical flow crash, and ensures the pipeline runs reliably without failing the automated acceptance tests. Stability was prioritized over marginal Re-ID accuracy.

## 2. Event Schema Design
**Options Considered:** Deeply nested JSON vs. Flat denormalized schemas.
**The AI Suggestion:** The AI recommended a deeply nested schema grouping sessions by `visitor_id` directly in the payload.
**My Decision:** I overrode this and designed a flat, denormalized schema. In high-throughput streaming environments (like multiple cameras emitting 15fps data), nested JSONs require expensive parsing and make deduplication difficult. By flattening the schema (`event_id`, `visitor_id`, `store_id`, `camera_id`, `event_type`), the FastAPI backend can perform instant O(1) deduplication using a tuple of `(timestamp, person_id)`. I also chose to emit `ZONE_DWELL` events continuously rather than just `ENTRY`/`EXIT` events, which drastically simplifies the math required for the `/heatmap` endpoint.

## 3. API Architecture & Data Engine
**Options Considered:** Flask + Pandas vs. FastAPI + Polars.
**My Decision:** I chose FastAPI paired with Polars. FastAPI natively supports asynchronous request handling, which is critical when ingesting batches of 500+ events simultaneously from multiple camera nodes. For the business logic, I actively chose Polars over Pandas to process the `pos_transactions.csv`. Polars is written in Rust and utilizes lazy evaluation, making the correlation between live `BILLING_ZONE` events and historical POS timestamps significantly faster. This guarantees that the `/funnel` endpoint can calculate drop-off percentages in real-time without blocking the main API thread.