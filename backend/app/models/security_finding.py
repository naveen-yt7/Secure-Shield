from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.core.database import Base

class SecurityFinding(Base):
    __tablename__ = "security_findings"

    id = Column(Integer, primary_key=True, index=True)
    upload_id = Column(String(36), ForeignKey("uploads.id"), nullable=False)
    rule_id = Column(String(64), nullable=False)
    category = Column(String(64), nullable=False) # "IDENTITY", "STRUCTURE", "ACTIVE_CONTENT", "MALWARE", "CONTAINER"
    severity = Column(String(32), nullable=False) # "LOW", "MEDIUM", "HIGH", "CRITICAL"
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    evidence = Column(Text, nullable=False)
    score_contribution = Column(Integer, default=0)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    upload = relationship("Upload", back_populates="security_findings")

