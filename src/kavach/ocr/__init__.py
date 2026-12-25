"""OCR / document text extraction.

``extract_text(path)`` routes by file type: PDFs via pypdf; images via Tesseract
first (local, fast) and, when Tesseract is missing/empty and the opt-in vision
fallback is on, via a Gemini-vision transcription. Always returns a (text, meta)
pair and never raises — a failure yields empty text with the reason in meta.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from kavach.config import get_settings
from kavach.ocr.tesseract import ocr_image, pdf_text
from kavach.ocr.vision_fallback import vision_ocr

__all__ = ["extract_text", "ocr_image", "pdf_text", "vision_ocr"]

_IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tiff", ".gif"}


def extract_text(path: str) -> tuple[str, dict[str, Any]]:
    ext = Path(path).suffix.lower()

    if ext == ".pdf":
        try:
            return pdf_text(path), {"engine": "pypdf"}
        except Exception as exc:
            return "", {"engine": "pypdf", "error": repr(exc)}

    if ext in _IMAGE_EXTS:
        text, confidence, engine = "", 0.0, "tesseract"
        try:
            text, confidence = ocr_image(path)
        except Exception:  # tesseract binary missing / unreadable image
            text, engine = "", "tesseract-unavailable"
        if not text.strip() and get_settings().use_vision_fallback:
            try:
                text = vision_ocr(path)
                engine, confidence = "gemini-vision", 1.0
            except Exception:
                pass
        return text, {"engine": engine, "confidence": round(confidence, 3)}

    return "", {"engine": "unsupported", "ext": ext}
