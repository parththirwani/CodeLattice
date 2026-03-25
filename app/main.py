from fastapi import FastAPI

app = FastAPI(
    title="GitNexus API",
    version="0.1.0",
    description="GitHub + Knowledge Graph + AI Chat Platform",
    openapi_url="/api/openapi.json"
)

@app.get("/health")
async def health():
    return {"status": "healthy"}
