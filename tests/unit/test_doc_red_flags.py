from __future__ import annotations

from kavach.tools.doc_red_flags import doc_red_flags


def _signals(result) -> set[str]:
    return {e["signal"] for e in result.evidence}


def test_flags_classic_scam(scam_text: str) -> None:
    result = doc_red_flags(text=scam_text)
    assert result.status == "ok"
    sigs = _signals(result)
    assert {"upfront_payment_request", "sensitive_data_request", "free_email_sender"} <= sigs
    # at least one high-severity finding
    assert any(e["severity"] == "high" for e in result.evidence)


def test_genuine_message_has_no_high_severity(genuine_text: str) -> None:
    result = doc_red_flags(text=genuine_text)
    assert result.status == "ok"
    assert not any(e["severity"] in {"high", "medium"} for e in result.evidence)


def test_latency_is_stamped(scam_text: str) -> None:
    result = doc_red_flags(text=scam_text)
    assert result.latency_ms >= 0
    assert result.tool == "doc_red_flags"
