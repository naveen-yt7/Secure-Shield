import pytest
from pathlib import Path
from app.storage.manager import StorageManager, SecurityStorageException
from app.core.config import settings

def test_sanitize_filename_removes_traversal_tokens():
    raw = "../../../etc/passwd"
    clean = StorageManager.sanitize_filename(raw)
    assert ".." not in clean
    assert "/" not in clean
    assert clean == "passwd"

def test_sanitize_filename_null_byte_stripped():
    raw = "photo.jpg\x00.exe"
    clean = StorageManager.sanitize_filename(raw)
    assert "\x00" not in clean
    assert clean == "photo.jpg.exe"

def test_randomized_uuid_storage_never_uses_original_name_on_disk():
    original = "malicious_exploit_script.sh"
    payload = b"echo 'hello'"
    
    stored_name, path, sha, size = StorageManager.save_to_quarantine(payload, original)
    
    # Verify stored_name is a UUID hex and not the original filename
    assert original not in stored_name
    assert stored_name.endswith(".bin")
    assert path.exists() is True
    
    # Cleanup
    StorageManager.delete_quarantine_file(stored_name)

def test_path_confinement_prevents_escape():
    # Outside directory target
    outside_path = settings.STORAGE_DIR.parent / "system_file.txt"
    is_safe = StorageManager.verify_path_confinement(settings.QUARANTINE_DIR, outside_path)
    assert is_safe is False

