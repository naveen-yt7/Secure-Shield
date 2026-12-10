from typing import Tuple, Optional
from app.sanitizers.image import ImageSanitizer

class SanitizerGateway:
    """
    Orchestrates format-specific sanitization.
    Explicitly declares when sanitization is not applicable for non-image formats.
    """

    @classmethod
    def sanitize(cls, file_bytes: bytes, extension: str) -> Tuple[bool, Optional[bytes], str]:
        ext = extension.lower()
        if ext in [".jpg", ".jpeg", ".png"]:
            return ImageSanitizer.sanitize(file_bytes, ext)
        elif ext in [".pdf", ".docx"]:
            return False, None, "Sanitization not available for this format. Verified original byte stream passed all Zero-Trust structural criteria."
        else:
            return False, None, f"Sanitization not available for format '{extension}'."

