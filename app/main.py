from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from app.api.routes import router as api_router
from app.db.database import Base, engine
from app.core.config import settings

# Create all database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="API for the Vintage Appraiser application",
    version="0.1.0",
)

app.include_router(api_router, prefix="/api")

@app.get("/api/health")
def health_check():
    return {"status": "ok", "message": "Vintage Appraiser API is running!"}

app.mount("/", StaticFiles(directory="app/static", html=True), name="static")
