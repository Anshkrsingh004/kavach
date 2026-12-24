"""OCR / document text extraction (Milestone 2).

Public contract (to implement): ``extract_text(path) -> (text, meta)`` where meta
records the engine used ("tesseract" | "gemini-vision") and a confidence score.
Strategy: Tesseract first (local, free, model-agnostic); fall back to a Gemini
vision call when Tesseract returns empty/garbled text. Requires the `ocr` extra
and the system `tesseract` binary.
"""
