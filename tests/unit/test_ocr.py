from __future__ import annotations

import pytest

from kavach.agent.nodes.ingest import ingest
from kavach.config import get_settings
from kavach.ocr import extract_text


def test_pdf_routes_to_pypdf(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("kavach.ocr.pdf_text", lambda p: "offer letter text")
    text, meta = extract_text("offer.pdf")
    assert text == "offer letter text"
    assert meta["engine"] == "pypdf"


def test_image_uses_tesseract(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("kavach.ocr.ocr_image", lambda p: ("deposit now", 0.9))
    text, meta = extract_text("screenshot.png")
    assert text == "deposit now"
    assert meta["engine"] == "tesseract"


def test_vision_fallback_when_tesseract_empty(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("KAVACH_USE_VISION_FALLBACK", "true")
    get_settings.cache_clear()
    monkeypatch.setattr("kavach.ocr.ocr_image", lambda p: ("", 0.0))
    monkeypatch.setattr("kavach.ocr.vision_ocr", lambda p: "text from vision model")
    text, meta = extract_text("blurry.jpg")
    assert text == "text from vision model"
    assert meta["engine"] == "gemini-vision"


def test_tesseract_missing_is_handled(monkeypatch: pytest.MonkeyPatch) -> None:
    def boom(p: str) -> tuple[str, float]:
        raise RuntimeError("tesseract is not installed")

    monkeypatch.setattr("kavach.ocr.ocr_image", boom)
    text, meta = extract_text("x.png")  # vision fallback off by default
    assert text == ""
    assert meta["engine"] == "tesseract-unavailable"


def test_unsupported_extension() -> None:
    text, meta = extract_text("notes.docx")
    assert text == ""
    assert meta["engine"] == "unsupported"


def test_ingest_merges_text_and_ocr(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        "kavach.ocr.extract_text", lambda p: ("pay Rs 2000 deposit", {"engine": "x"})
    )
    out = ingest({"raw_input": {"text": "see screenshot", "image_paths": ["s.png"]}})
    assert "see screenshot" in out["extracted_text"]
    assert "pay Rs 2000 deposit" in out["extracted_text"]
    assert out["ocr_meta"]["s.png"] == {"engine": "x"}
