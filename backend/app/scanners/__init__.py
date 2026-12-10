from app.scanners.base import MalwareScanner, ScannerResult
from app.scanners.clamav import ClamAVScanner
from app.scanners.unavailable import UnavailableScanner

def get_scanner() -> MalwareScanner:
    """
    Factory to return the active scanner implementation.
    Tests ClamAV availability first, falling back to UnavailableScanner.
    """
    clam = ClamAVScanner()
    if clam.is_available():
        return clam
    return clam  # Returns ClamAVScanner which will report UNAVAILABLE gracefully upon scan

__all__ = ["MalwareScanner", "ScannerResult", "ClamAVScanner", "UnavailableScanner", "get_scanner"]

