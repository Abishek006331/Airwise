
from fastapi import FastAPI
from backend.api import router

app = FastAPI(
    title="AirWise API",
    description="Intelligent Air Quality Monitoring System",
    version="1.0.0"
)

app.include_router(router)


@app.get("/health")
def health_check():
    return {
        "status": "Healthy",
        "project": "AirWise"
    }
