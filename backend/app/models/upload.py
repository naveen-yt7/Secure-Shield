from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
import uuid
from app.core.database import Base

class Upload(Base):
    __tablename__ = "uploads"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()), index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    
    # Filename & paths
    original_filename = Column(String(255), nullable=False)
    stored_filename = Column(String(255), nullable=False) # randomized UUID filename, e.g. "8b1f...bin"
    extension = Column(String(32), nullable=False)
    
    # Metadata
    declared_mime = Column(String(128), nullable=False)
    detected_mime = Column(String(128), nullable=False)
    size_bytes = Column(Integer, nullable=False)
    sha256 = Column(String(64), index=True, nullable=False)
    magic_signature = Column(String(128), nullable=True)
    document_category = Column(String(64), default="general") # "photograph", "signature", "id_proof", "certificate"
    
    # Decision & Risk
    status = Column(String(32), default="QUARANTINED") # "SAFE", "QUARANTINED", "BLOCKED", "REJECTED"
    decision = Column(String(64), default="QUARANTINED") # "ALLOW", "QUARANTINE", "BLOCK"
    risk_score = Column(Integer, default=0) # 0 - 100
    severity = Column(String(32), default="LOW") # "LOW", "MEDIUM", "HIGH", "CRITICAL"
    storage_zone = Column(String(32), default="quarantine") # "quarantine", "trusted", "rejected"
    is_sanitized = Column(Boolean, default=False)
    sanitization_details = Column(String(255), nullable=True)
    
    # Latency tracking (actual measured values)
    upload_duration_ms = Column(Float, default=0.0)
    analysis_duration_ms = Column(Float, default=0.0)
    scan_duration_ms = Column(Float, default=0.0)
    total_duration_ms = Column(Float, default=0.0)
    
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), index=True)
    
    # Relationships
    user = relationship("User", backref="uploads")
    scan_results = relationship("ScanResult", back_populates="upload", cascade="all, delete-orphan")
    security_findings = relationship("SecurityFinding", back_populates="upload", cascade="all, delete-orphan")
    audit_logs = relationship("AuditLog", back_populates="upload", cascade="all, delete-orphan")

