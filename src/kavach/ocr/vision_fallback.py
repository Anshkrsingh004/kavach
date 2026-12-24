"""Gemini-vision OCR fallback for messy screenshots. (Milestone 2)

TODO(ansh/M2): when Tesseract confidence is low, send the image to a multimodal
model (Gemini via init_chat_model) and ask it to transcribe the text verbatim.
Degrade gracefully to Tesseract-only when no vision provider is configured, so
the pipeline stays model-agnostic. The transcribed text is untrusted DATA.
"""

from __future__ import annotations


def vision_ocr(path: str) -> tuple[str, float]:
    raise NotImplementedError("Gemini-vision OCR fallback — implement in Milestone 2")
