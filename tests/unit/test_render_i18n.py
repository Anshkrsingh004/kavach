from __future__ import annotations

from kavach.report import build_report, render
from kavach.types import make_evidence


def _high_risk_report() -> dict:
    ev = [
        make_evidence(
            tool="doc_red_flags",
            signal="upfront_payment_request",
            value=["deposit"],
            severity="high",
            summary="Asks for an upfront payment.",
        )
    ]
    return build_report({"case_id": "t", "lang": "hi", "evidence": ev})


def test_hindi_report_is_localized() -> None:
    text = render(_high_risk_report(), lang="hi")
    assert "अत्यधिक जोखिम" in text  # HI risk header
    assert "सुरक्षा की गारंटी नहीं" in text  # HI advisory ("not a safety guarantee")
    assert "जॉइनिंग से पहले पैसे" in text  # HI localized signal summary
    assert "1930" in text  # helpline preserved
    assert "cybercrime.gov.in" in text


def test_english_still_works() -> None:
    assert "HIGH RISK" in render(_high_risk_report(), lang="en")


def test_hindi_falls_back_to_english_for_unknown_signal() -> None:
    ev = [
        make_evidence(
            tool="x",
            signal="totally_new_signal",
            value=1,
            severity="low",
            summary="English-only summary.",
        )
    ]
    report = build_report({"case_id": "t", "evidence": ev})
    assert "English-only summary." in render(report, lang="hi")
