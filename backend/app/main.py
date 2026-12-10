import os
import time
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager

from app.core.config import settings
from app.core.database import engine, Base, SessionLocal
from app.api import api_router
from app.models.user import User
from app.api.auth import hash_password
from fixtures.generator import TestFixtureGenerator

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize DB tables
    Base.metadata.create_all(bind=engine)
    
    # Ensure default users exist
    db = SessionLocal()
    try:
        admin_user = db.query(User).filter(User.email == "admin@secureshield.edu").first()
        if not admin_user:
            admin_user = User(
                email="admin@secureshield.edu",
                hashed_password=hash_password("Admin@123"),
                full_name="SOC Chief Administrator",
                role="admin"
            )
            db.add(admin_user)
            db.commit()
    finally:
        db.close()

    # Generate initial test fixtures
    try:
        TestFixtureGenerator.generate_all()
    except Exception as e:
        print(f"Fixture initialization notice: {e}")
        
    yield

app = FastAPI(
    title=settings.PROJECT_NAME,
    description=settings.PROJECT_DESCRIPTION,
    version=settings.VERSION,
    lifespan=lifespan
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security Headers & Exception Handling Middleware
@app.middleware("http")
async def security_headers_middleware(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate"
    return response

# Include API Router
app.include_router(api_router, prefix=settings.API_V1_STR)

@app.get("/")
def root():
    return {
        "system": settings.PROJECT_NAME,
        "tagline": settings.PROJECT_DESCRIPTION,
        "version": settings.VERSION,
        "docs_url": "/docs",
        "api_endpoint": settings.API_V1_STR
    }


