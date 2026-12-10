from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.core.database import Base

class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    upload_id = Column(String(36), ForeignKey("uploads.id"), nullable=True)
    action = Column(String(64), nullable=False) # e.g. "UPLOAD_RECEIVED", "QUARANTINED", "PROMOTED_TO_TRUSTED"
    actor = Column(String(128), default="system_gateway")
    ip_address = Column(String(64), default="127.0.0.1")
    details = Column(Text, nullable=True)
    timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc), index=True)

    upload = relationship("Upload", back_populates="audit_logs")

