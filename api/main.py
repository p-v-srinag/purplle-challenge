from fastapi import FastAPI
from api.routers import events, funnel

app = FastAPI(title="Purplle Store Intelligence API")

# Include modular routers
app.include_router(events.router)
app.include_router(funnel.router)

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "Store Intelligence"}