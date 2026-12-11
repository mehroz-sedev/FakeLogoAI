
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .database import Base, engine
from . import models

from .routes.auth import router as auth_router
from .routes.reference_logos import router as reference_logos_router
from .routes.detection import router as detection_router
from .routes.history import router as history_router


# Create database tables
Base.metadata.create_all(bind=engine)


# Create uploads directory
Path("uploads").mkdir(parents=True, exist_ok=True)


# Initialize FastAPI
app = FastAPI(
    title="dect_logo API",
    description="AI-assisted logo similarity detection system",
    version="1.0.0",
)


# Serve uploaded images
app.mount(
    "/uploads",
    StaticFiles(directory="uploads"),
    name="uploads",
)


# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Register API routers
app.include_router(auth_router)
app.include_router(reference_logos_router)
app.include_router(detection_router)
app.include_router(history_router)


@app.get("/")
def home():
    return {
        "message": "Welcome to dect_logo API",
        "status": "working",
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "database": "connected",
    }
