"""Tesseract OCR for screenshots + PDF text extraction. (Milestone 2)

TODO(ansh/M2): implement with `pytesseract` + `pillow` (preprocess: grayscale,
threshold, upscale) and `pypdf` for born-digital PDFs. Return (text, confidence).
Import those libs inside the functions so the package imports without the `ocr`
extra. Requires the system `tesseract` binary (see README setup).
"""

from __future__ import annotations


def ocr_image(path: str) -> tuple[str, float]:
    raise NotImplementedError("Tesseract OCR — implement in Milestone 2")


def pdf_text(path: str) -> tuple[str, float]:
    raise NotImplementedError("PDF text extraction — implement in Milestone 2")
