"""ingest node — normalize raw input (text + images + PDFs) into one text blob."""

from __future__ import annotations

from typing import Any

from kavach.agent.state import InvestigationState


def ingest(state: InvestigationState) -> dict[str, Any]:
    """Collapse ``raw_input`` into ``extracted_text``.

    Text is used as-is; images and PDFs are run through OCR (``kavach.ocr``:
    Tesseract, with an opt-in Gemini-vision fallback, and pypdf for PDFs). OCR
    engine/confidence per file is recorded in ``ocr_meta``. Never raises.
    """
    raw = state.get("raw_input", {}) or {}
    parts: list[str] = []
    if raw.get("text"):
        parts.append(str(raw["text"]).strip())

    ocr_meta: dict[str, Any] = {}
    paths = list(raw.get("image_paths") or []) + list(raw.get("pdf_paths") or [])
    if paths:
        from kavach.ocr import extract_text

        for path in paths:
            try:
                text, meta = extract_text(path)
            except Exception as exc:  # defensive — extract_text shouldn't raise
                text, meta = "", {"engine": "error", "error": repr(exc)}
            if text.strip():
                parts.append(text.strip())
            ocr_meta[path] = meta

    return {
        "extracted_text": "\n\n".join(p for p in parts if p),
        "ocr_meta": ocr_meta,
        "status": "running",
    }
