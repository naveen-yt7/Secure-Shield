from fastapi import APIRouter
from app.scanners import ClamAVScanner, get_scanner
from app.core.config import settings

router = APIRouter(tags=["Health & Status"])

@router.get("/health")
def health_check():
    return {
        "status": "ONLINE",
        "service": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "mode": "Zero-Trust Active Isolation"
    }

@router.get("/scanner/status")
def scanner_status():
    clam = ClamAVScanner()
    is_clam_online = clam.is_available()
    active_scanner = get_scanner()
    
    return {
        "antivirus_service": "ClamAV",
        "is_connected": is_clam_online,
        "clamav_host": f"{settings.CLAMAV_HOST}:{settings.CLAMAV_PORT}",
        "status_label": "ClamAV Online & Active" if is_clam_online else "Antivirus Scanner Unavailable (Deterministic Engine Active)",
        "active_engine": "ClamAV Daemon / Scanner" if is_clam_online else "Zero-Trust Structural Rule Engine",
        "zero_trust_status": "ENFORCED"
    }

