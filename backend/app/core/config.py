import os
from pathlib import Path
from typing import List, Dict
from pydantic_settings import BaseSettings

BASE_DIR = Path(__file__).resolve().parent.parent.parent
WORKSPACE_DIR = BASE_DIR.parent

class Settings(BaseSettings):
    PROJECT_NAME: str = "SecureFile Shield"
    PROJECT_DESCRIPTION: str = "Zero-Trust Malicious File Detection & Secure Upload Gateway"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api"
    
    BASE_DIR: Path = BASE_DIR
    WORKSPACE_DIR: Path = WORKSPACE_DIR
    
    # Security & Auth
    SECRET_KEY: str = "securefile-shield-super-secret-jwt-key-hackathon-2026"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 hours
    
    # Storage paths
    STORAGE_DIR: Path = WORKSPACE_DIR / "storage"
    QUARANTINE_DIR: Path = WORKSPACE_DIR / "storage" / "quarantine"
    TRUSTED_DIR: Path = WORKSPACE_DIR / "storage" / "trusted"
    FIXTURES_DIR: Path = BASE_DIR / "fixtures"
    
    # Database
    DATABASE_URL: str = f"sqlite:///{BASE_DIR}/securefile_shield.db"
    
    # Upload constraints
    MAX_FILE_SIZE_BYTES: int = 10 * 1024 * 1024  # 10 MB limit for MVP
    MAX_REQUEST_BODY_BYTES: int = 15 * 1024 * 1024  # 15 MB
    
    # Allowlist definitions
    ALLOWED_EXTENSIONS: List[str] = [".jpg", ".jpeg", ".png", ".pdf", ".docx"]
    ALLOWED_MIME_TYPES: List[str] = [
        "image/jpeg",
        "image/png",
        "application/pdf",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "application/zip"  # DOCX is packaged as a zip
    ]
    
    # Risk Engine Thresholds (0 - 100)
    RISK_LOW_MAX: int = 30       # 0-30: LOW (ALLOW)
    RISK_MEDIUM_MAX: int = 60    # 31-60: MEDIUM (Conditional ALLOW / QUARANTINE)
    RISK_HIGH_MAX: int = 80      # 61-80: HIGH (QUARANTINE)
    # 81-100: CRITICAL (BLOCK & QUARANTINE)
    
    # ClamAV Configuration
    CLAMAV_HOST: str = "127.0.0.1"
    CLAMAV_PORT: int = 3310
    CLAMAV_TIMEOUT_SECONDS: int = 5
    
    # CORS
    CORS_ORIGINS: List[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
        "*"
    ]

    class Config:
        case_sensitive = True

settings = Settings()

# Ensure directories exist
os.makedirs(settings.QUARANTINE_DIR, exist_ok=True)
os.makedirs(settings.TRUSTED_DIR, exist_ok=True)
os.makedirs(settings.FIXTURES_DIR, exist_ok=True)
