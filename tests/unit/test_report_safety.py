"""Tests for the SAFETY INVARIANT: a report must never assert something is safe,
and the 'no red flags' verdict must always carry the 'verify directly' advisory."""

from __future__ import annotations

from kavach.report import assess_risk, build_report, render
from kavach.types import make_evidence

# Phrases that would wrongly reassure a user. None may appear in any report.
_FORBIDDEN = ["is safe", "looks safe", "completely safe", "perfectly safe", "it's safe"]


def test_no_evidence_is_no_red_flags_not_safe() -> None:
    level, _, _ = assess_risk([])
    assert level == "no_red_flags_found"


def test_rendered_report_never_claims_safe() -> None:
    report = build_report({"case_id": "t", "lang": "en", "evidence": []})
    text = render(report, lang="en").lower()
    for phrase in _FORBIDDEN:
        assert phrase not in text
    assert "not a safety guarantee" in text
    assert "verify directly" in text
    assert "1930" in text
    assert "cybercrime.gov.in" in text


def test_high_severity_evidence_is_high_risk() -> None:
    ev = [
        make_evidence(
            tool="doc_red_flags",
            signal="upfront_payment_request",
            value=["security deposit"],
            severity="high",
            summary="Asks for an upfront payment.",
        )
    ]
    level, _, _ = assess_risk(ev)
    assert level == "high_risk"
    report = build_report({"case_id": "t", "lang": "en", "evidence": ev})
    assert "HIGH RISK" in render(report, lang="en")
