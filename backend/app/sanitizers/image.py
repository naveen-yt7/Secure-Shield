import io
from typing import Tuple, Optional
from PIL import Image

class ImageSanitizer:
    """
    Sanitizes approved images by safely decoding the bitstream and re-encoding
    into a clean container, stripping all EXIF metadata, embedded comments, and trailing payloads.
    """

    @classmethod
    def sanitize(cls, file_bytes: bytes, extension: str) -> Tuple[bool, Optional[bytes], str]:
        ext = extension.lower()
        if ext not in [".jpg", ".jpeg", ".png"]:
            return False, None, "Sanitization not available for this format."

        try:
            in_buf = io.BytesIO(file_bytes)
            with Image.open(in_buf) as img:
                # Force image conversion to RGB/RGBA to strip any non-standard color tables or channels
                if ext in [".jpg", ".jpeg"]:
                    clean_img = img.convert("RGB")
                    out_buf = io.BytesIO()
                    # Re-encode fresh JPEG without EXIF
                    clean_img.save(out_buf, format="JPEG", quality=92, optimize=True)
                elif ext == ".png":
                    # Keep RGBA or RGB
                    clean_img = img.convert("RGBA") if img.mode == "RGBA" else img.convert("RGB")
                    out_buf = io.BytesIO()
                    # Re-encode fresh PNG without ancillary text chunks
                    clean_img.save(out_buf, format="PNG", optimize=True)
                else:
                    return False, None, "Unsupported image format for sanitization."

                sanitized_bytes = out_buf.getvalue()
                details = f"Decoded pixel matrix, stripped EXIF/ancillary chunks, re-encoded clean {ext.upper()[1:]} buffer ({len(sanitized_bytes)} bytes)."
                return True, sanitized_bytes, details

        except Exception as e:
            return False, None, f"Sanitization error during image re-encoding: {str(e)}"
