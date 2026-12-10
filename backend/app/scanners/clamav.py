import socket
import time
import subprocess
import shutil
from pathlib import Path
from app.scanners.base import MalwareScanner, ScannerResult
from app.core.config import settings

class ClamAVScanner(MalwareScanner):
    """
    ClamAV Scanner integration using daemon protocol (INSTREAM / SCAN)
    or local clamscan binary fallback.
    """

    def __init__(self, host: str = None, port: int = None, timeout: int = None):
        self.host = host or settings.CLAMAV_HOST
        self.port = port or settings.CLAMAV_PORT
        self.timeout = timeout or settings.CLAMAV_TIMEOUT_SECONDS

    def is_available(self) -> bool:
        # Check TCP daemon
        try:
            with socket.create_connection((self.host, self.port), timeout=1.0) as s:
                s.sendall(b"zPING\0")
                resp = s.recv(1024)
                if b"PONG" in resp:
                    return True
        except Exception:
            pass

        # Check clamscan CLI binary
        if shutil.which("clamscan") is not None:
            return True

        return False

    def scan_file(self, file_path: Path) -> ScannerResult:
        start_time = time.perf_counter()

        # 1. Attempt TCP ClamD INSTREAM
        try:
            with socket.create_connection((self.host, self.port), timeout=self.timeout) as s:
                s.sendall(b"zINSTREAM\0")
                with open(file_path, "rb") as f:
                    while chunk := f.read(2048):
                        size = len(chunk)
                        s.sendall(size.to_bytes(4, byteorder="big") + chunk)
                s.sendall((0).to_bytes(4, byteorder="big"))
                
                response = s.recv(4096).decode("utf-8", errors="ignore")
                duration = round((time.perf_counter() - start_time) * 1000, 2)

                if "OK" in response:
                    return ScannerResult(
                        scanner_name="ClamAV Antivirus Daemon",
                        status="CLEAN",
                        details="No threat signature detected in ClamAV database.",
                        duration_ms=duration
                    )
                elif "FOUND" in response:
                    # e.g., "stream: Eicar-Signature FOUND"
                    threat = response.replace("stream:", "").replace("FOUND", "").strip()
                    return ScannerResult(
                        scanner_name="ClamAV Antivirus Daemon",
                        status="INFECTED",
                        details=f"ClamAV signature match: {threat}",
                        threat_name=threat,
                        duration_ms=duration
                    )
                else:
                    return ScannerResult(
                        scanner_name="ClamAV Antivirus Daemon",
                        status="ERROR",
                        details=f"Unexpected ClamAV daemon response: {response}",
                        duration_ms=duration
                    )
        except Exception as daemon_err:
            pass

        # 2. Attempt CLI fallback if clamscan installed
        if shutil.which("clamscan"):
            try:
                proc = subprocess.run(
                    ["clamscan", "--no-summary", str(file_path)],
                    capture_output=True,
                    text=True,
                    timeout=self.timeout
                )
                duration = round((time.perf_counter() - start_time) * 1000, 2)
                if proc.returncode == 0:
                    return ScannerResult(
                        scanner_name="ClamAV CLI Scanner",
                        status="CLEAN",
                        details="No threat signature detected by clamscan.",
                        duration_ms=duration
                    )
                elif proc.returncode == 1:
                    threat = proc.stdout.strip()
                    return ScannerResult(
                        scanner_name="ClamAV CLI Scanner",
                        status="INFECTED",
                        details=f"Threat detected: {threat}",
                        threat_name=threat,
                        duration_ms=duration
                    )
            except Exception:
                pass

        # If daemon or CLI unavailable
        duration = round((time.perf_counter() - start_time) * 1000, 2)
        return ScannerResult(
            scanner_name="ClamAV Antivirus",
            status="UNAVAILABLE",
            details="ClamAV daemon or clamscan binary is not active in this environment. Deterministic Zero-Trust validation pipeline active.",
            duration_ms=duration
        )

