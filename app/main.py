from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os

from app.api import documents, query, dashboard, auth, export
from app.core.config import settings
from app.core.database import engine, Base
from app.models import document, user, refresh_token

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Legal Intel Dashboard API",
    description="API for legal document processing and querying",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api", tags=["authentication"])
app.include_router(documents.router, prefix="/api", tags=["documents"])
app.include_router(query.router, prefix="/api", tags=["query"])
app.include_router(dashboard.router, prefix="/api", tags=["dashboard"])
app.include_router(export.router, prefix="/api/export", tags=["export"])

if os.path.exists("uploads"):
    app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

@app.get("/")
async def root():
    return {"message": "Legal Intel Dashboard API", "version": "1.0.0"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}
