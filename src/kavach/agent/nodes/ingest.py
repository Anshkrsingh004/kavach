"""ingest node — normalize raw input into plain text for analysis."""

from __future__ import annotations

from typing import Any

from kavach.agent.state import InvestigationState


def ingest(state: InvestigationState) -> dict[str, Any]:
    """Collapse ``raw_input`` into ``extracted_text``.

    M1: text only. TODO(ansh/M2): when ``raw_input`` has ``image_paths`` /
    ``pdf_paths``, run OCR via ``kavach.ocr`` (Tesseract + Gemini-vision fallback)
    and PDF text extraction, append the results, and record engine + confidence
    in ``ocr_meta``.
    """
    raw = state.get("raw_input", {}) or {}
    text = (raw.get("text") or "").strip()
    return {"extracted_text": text, "status": "running"}
