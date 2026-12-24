from __future__ import annotations

from kavach.ingest.extractors import extract_entities


def test_extracts_core_entities(scam_text: str) -> None:
    e = extract_entities(scam_text)
    assert "amzon.hr007@gmail.com" in e["emails"]
    assert "gmail.com" in e["domains"]
    assert "careers-infotech.top" in e["domains"]
    assert "9876543210" in e["phone_numbers"]
    assert e["money_demanded"] and "1999" in e["money_demanded"]


def test_genuine_has_company_domain(genuine_text: str) -> None:
    e = extract_entities(genuine_text)
    assert "rekha.m@zohocorp.com" in e["emails"]
    assert "zohocorp.com" in e["domains"]
    assert "careers.zoho.com" in e["domains"]


def test_empty_text_is_safe() -> None:
    e = extract_entities("")
    assert e["emails"] == []
    assert e["money_demanded"] is None
