from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.core.database import Base

class ScanResult(Base):
    __tablename__ = "scan_results"

    id = Column(Integer, primary_key=True, index=True)
    upload_id = Column(String(36), ForeignKey("uploads.id"), nullable=False)
    scanner_name = Column(String(64), nullable=False) # e.g. "ClamAV Antivirus", "Format Structural Engine"
    scanner_status = Column(String(32), nullable=False) # "CLEAN", "INFECTED", "UNAVAILABLE", "WARNING"
    scanner_result = Column(Text, nullable=False)
    scan_duration_ms = Column(Float, default=0.0)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    upload = relationship("Upload", back_populates="scan_results")

