"""Tesseract OCR for images + text extraction for PDFs.

Heavy libs (pytesseract/PIL/pypdf) are imported lazily so importing this module
never requires the `ocr` extra. ``ocr_image`` needs the system ``tesseract``
binary; if it's missing, pytesseract raises and the caller falls back.
"""

from __future__ import annotations


def ocr_image(path: str) -> tuple[str, float]:
    """Return (text, mean_confidence 0..1) for an image via Tesseract.

    Preprocesses (grayscale + upscale small images) to help accuracy on
    low-resolution screenshots.
    """
    import pytesseract
    from PIL import Image, ImageOps

    img = ImageOps.grayscale(Image.open(path))
    if max(img.size) < 1000:  # upscale small screenshots
        img = img.resize((img.width * 2, img.height * 2))

    data = pytesseract.image_to_data(img, output_type=pytesseract.Output.DICT)
    words = [w for w in data["text"] if w and w.strip()]
    confs = [int(c) for c in data["conf"] if str(c).lstrip("-").isdigit() and int(c) >= 0]
    text = " ".join(words)
    confidence = (sum(confs) / len(confs) / 100.0) if confs else 0.0
    return text, confidence


def pdf_text(path: str) -> str:
    """Extract embedded text from a (born-digital) PDF via pypdf."""
    from pypdf import PdfReader

    reader = PdfReader(path)
    return "\n".join((page.extract_text() or "") for page in reader.pages).strip()
