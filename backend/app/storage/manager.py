import os
import re
import uuid
import hashlib
import shutil
from pathlib import Path
from typing import Tuple, Optional
from app.core.config import settings

class SecurityStorageException(Exception):
    pass

class StorageManager:
    """
    Manages physical isolation between Quarantine and Trusted storage zones.
    Enforces randomized UUID file naming, path traversal protection, and safe promotions.
    """

    @staticmethod
    def sanitize_filename(raw_filename: str) -> str:
        """
        Sanitizes client-provided filename.
        Removes null bytes, directory traversal patterns, and illegal Windows/Linux characters.
        """
        if not raw_filename:
            return "unnamed_upload.bin"
        
        # Strip null bytes & control chars
        cleaned = raw_filename.replace("\x00", "").strip()
        
        # Remove path traversal tokens like ../ or ..\
        cleaned = re.sub(r"(\.\./|\.\.\\)", "", cleaned)
        
        # Take only the base name (no directory paths allowed)
        cleaned = os.path.basename(cleaned)
        
        # Replace dangerous characters with underscore
        cleaned = re.sub(r'[^a-zA-Z0-9_\-\. ]', '_', cleaned)
        
        # Avoid reserved filenames or empty results
        if not cleaned or cleaned.startswith('.'):
            cleaned = f"upload_{cleaned}"
            
        return cleaned[:200]

    @staticmethod
    def verify_path_confinement(base_dir: Path, target_path: Path) -> bool:
        """
        Verifies that target_path strictly resolves inside base_dir, preventing path traversal.
        """
        try:
            resolved_base = base_dir.resolve()
            resolved_target = target_path.resolve()
            return resolved_target.is_relative_to(resolved_base)
        except Exception:
            return False

    @classmethod
    def save_to_quarantine(cls, file_bytes: bytes, original_filename: str) -> Tuple[str, Path, str, int]:
        """
        Saves uploaded untrusted bytes to Quarantine storage using a randomized UUID name.
        NEVER uses client-supplied filename on disk.
        Returns (stored_filename, quarantine_path, sha256_hash, size_bytes).
        """
        # Generate randomized storage filename
        file_uuid = uuid.uuid4().hex
        stored_filename = f"{file_uuid}.bin"
        
        quarantine_path = settings.QUARANTINE_DIR / stored_filename
        
        # Security check: verify path confinement
        if not cls.verify_path_confinement(settings.QUARANTINE_DIR, quarantine_path):
            raise SecurityStorageException("Potential path traversal attempt detected during quarantine write.")
            
        # Calculate SHA-256 hash
        sha256_hash = hashlib.sha256(file_bytes).hexdigest()
        size_bytes = len(file_bytes)
        
        # Write bytes strictly into quarantine directory
        with open(quarantine_path, "wb") as f:
            f.write(file_bytes)
            
        return stored_filename, quarantine_path, sha256_hash, size_bytes

    @classmethod
    def get_quarantine_path(cls, stored_filename: str) -> Path:
        """
        Returns validated path to quarantined file.
        """
        sanitized = os.path.basename(stored_filename)
        path = settings.QUARANTINE_DIR / sanitized
        if not cls.verify_path_confinement(settings.QUARANTINE_DIR, path):
            raise SecurityStorageException("Access violation: invalid quarantine path.")
        return path

    @classmethod
    def get_trusted_path(cls, stored_filename: str) -> Path:
        """
        Returns validated path to trusted file.
        """
        sanitized = os.path.basename(stored_filename)
        path = settings.TRUSTED_DIR / sanitized
        if not cls.verify_path_confinement(settings.TRUSTED_DIR, path):
            raise SecurityStorageException("Access violation: invalid trusted path.")
        return path

    @classmethod
    def promote_to_trusted(
        cls, 
        stored_filename: str, 
        sanitized_bytes: Optional[bytes] = None
    ) -> Tuple[Path, int, str]:
        """
        Moves or writes an approved file into Trusted storage.
        If sanitized_bytes is provided, writes the sanitized version.
        Otherwise copies verified bytes from quarantine.
        Returns (trusted_path, new_size, new_sha256).
        """
        trusted_path = cls.get_trusted_path(stored_filename)
        quarantine_path = cls.get_quarantine_path(stored_filename)
        
        if sanitized_bytes is not None:
            # Write sanitized payload
            with open(trusted_path, "wb") as f:
                f.write(sanitized_bytes)
            new_sha256 = hashlib.sha256(sanitized_bytes).hexdigest()
            new_size = len(sanitized_bytes)
        else:
            # Copy verified bytes from quarantine
            if not quarantine_path.exists():
                raise SecurityStorageException("Quarantine file not found for promotion.")
            shutil.copy2(quarantine_path, trusted_path)
            with open(trusted_path, "rb") as f:
                data = f.read()
            new_sha256 = hashlib.sha256(data).hexdigest()
            new_size = len(data)
            
        return trusted_path, new_size, new_sha256

    @classmethod
    def delete_quarantine_file(cls, stored_filename: str) -> bool:
        """
        Safely removes file from quarantine storage.
        """
        try:
            path = cls.get_quarantine_path(stored_filename)
            if path.exists():
                os.remove(path)
                return True
            return False
        except Exception:
            return False

    @classmethod
    def delete_trusted_file(cls, stored_filename: str) -> bool:
        """
        Safely removes file from trusted storage.
        """
        try:
            path = cls.get_trusted_path(stored_filename)
            if path.exists():
                os.remove(path)
                return True
            return False
        except Exception:
            return False

