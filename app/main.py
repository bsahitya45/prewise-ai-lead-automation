from fastapi import FastAPI

from app.db.database import init_db
from app.api.routes import router as leads_router

app = FastAPI(
    title="Prewise AI Lead Automation",
    description="Agentic AI system for automated lead qualification, scoring and routing.",
    version="1.0.0"
)


@app.on_event("startup")
def startup_event():
    init_db()


app.include_router(leads_router)


@app.get("/")
def home():
    return {
        "message": "Prewise AI Lead Automation API is running!"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}