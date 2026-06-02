# System Architecture: Store Intelligence

## 1. Data Flow
Raw Video -> RT-DETR (Detection) -> BoT-SORT (Tracking) -> Zone Mapping -> FastAPI -> Polars (POS Correlation)

## 2. API Design
Built with FastAPI for asynchronous, non-blocking event ingestion.