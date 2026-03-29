from fastapi import FastAPI
from app.api import api_router

app = FastAPI(
    title="CodeLattice API",
    version="0.1.0",
    description="GitHub + Knowledge Graph + AI Chat Platform",
    openapi_url="/api/openapi.json"
)

@app.get("/health")
async def health():
    return {"status": "healthy"}

app.include_router(api_router, prefix="/api")