import io
from typing import Dict, Any, List, Tuple
from PIL import Image

class ImageStructuralAnalyzer:
    """
    Safely validates structural decoding of JPEG and PNG image bitstreams.
    Extracts dimensions, color mode, EXIF presence, and detects malformed image payloads.
    """

    MAX_DIMENSION = 10000 # Prevent Decompression Bomb DoS

    @classmethod
    def analyze(cls, file_bytes: bytes, extension: str) -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
        findings: List[Dict[str, Any]] = []
        metadata: Dict[str, Any] = {
            "format": "UNKNOWN",
            "width": 0,
            "height": 0,
            "mode": "UNKNOWN",
            "has_exif": False,
            "color_palette": None
        }

        try:
            # Safely open image in memory buffer
            image_buf = io.BytesIO(file_bytes)
            with Image.open(image_buf) as img:
                # 1. Structural verification
                img.verify()

            # Re-open to load pixel data and check decompression
            image_buf.seek(0)
            with Image.open(image_buf) as img:
                metadata["format"] = img.format
                metadata["width"] = img.width
                metadata["height"] = img.height
                metadata["mode"] = img.mode
                
                # Check EXIF
                exif_data = img.getexif()
                if exif_data and len(exif_data) > 0:
                    metadata["has_exif"] = True
                    metadata["exif_tag_count"] = len(exif_data)

                # Check dimensions
                if img.width <= 0 or img.height <= 0:
                    findings.append({
                        "rule_id": "RULE_IMAGE_DIMENSION_ANOMALY",
                        "evidence": f"Zero or negative dimensions detected: {img.width}x{img.height}"
                    })
                elif img.width > cls.MAX_DIMENSION or img.height > cls.MAX_DIMENSION:
                    findings.append({
                        "rule_id": "RULE_IMAGE_DIMENSION_ANOMALY",
                        "evidence": f"Excessive image resolution ({img.width}x{img.height}) exceeds safety limit of {cls.MAX_DIMENSION}px"
                    })

                # Test pixel decode
                img.load()

        except Exception as e:
            findings.append({
                "rule_id": "RULE_IMAGE_MALFORMED",
                "evidence": f"Pillow image parser raised exception during decompression: {type(e).__name__}: {str(e)}"
            })

        return metadata, findings
