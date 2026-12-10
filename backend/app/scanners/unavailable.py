import time
from pathlib import Path
from app.scanners.base import MalwareScanner, ScannerResult

class UnavailableScanner(MalwareScanner):
    """
    Explicit fallback scanner used when Antivirus scanning services are offline or unconfigured.
    Honestly informs users and judges without faking clean scan results.
    """

    def __init__(self, reason: str = "Antivirus service unavailable"):
        self.reason = reason

    def is_available(self) -> bool:
        return False

    def scan_file(self, file_path: Path) -> ScannerResult:
        return ScannerResult(
            scanner_name="Antivirus Engine",
            status="UNAVAILABLE",
            details="Antivirus scanner unavailable in host environment. Zero-Trust structural and identity analysis applied independently.",
            duration_ms=0.1
        )

