from abc import ABC, abstractmethod
from typing import Dict, Any
from pathlib import Path

class ScannerResult:
    def __init__(
        self,
        scanner_name: str,
        status: str,  # "CLEAN", "INFECTED", "UNAVAILABLE", "ERROR"
        details: str,
        threat_name: str = None,
        duration_ms: float = 0.0
    ):
        self.scanner_name = scanner_name
        self.status = status
        self.details = details
        self.threat_name = threat_name
        self.duration_ms = duration_ms

    def to_dict(self) -> Dict[str, Any]:
        return {
            "scanner_name": self.scanner_name,
            "status": self.status,
            "details": self.details,
            "threat_name": self.threat_name,
            "duration_ms": self.duration_ms
        }

class MalwareScanner(ABC):
    """
    Abstract base class for all malware scanning engines.
    """

    @abstractmethod
    def is_available(self) -> bool:
        """Checks if the scanner engine is reachable and functioning."""
        pass

    @abstractmethod
    def scan_file(self, file_path: Path) -> ScannerResult:
        """Performs scan on a target file path."""
        pass
