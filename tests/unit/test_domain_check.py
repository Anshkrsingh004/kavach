from __future__ import annotations

from kavach.tools.domain_check import detect_lookalike, domain_check


def test_detects_typosquat() -> None:
    match = detect_lookalike("careers.flipcart.top")
    assert match is not None
    assert match["brand"] == "flipkart"


def test_exact_brand_is_not_a_lookalike() -> None:
    assert detect_lookalike("careers.zoho.com") is None  # exact brand "zoho"
    assert detect_lookalike("google.com") is None


def test_legit_brandish_domain_not_flagged() -> None:
    # "zohocorp" is Zoho's real domain — must not be flagged as a look-alike.
    assert detect_lookalike("zohocorp.com") is None


def test_tool_offline_returns_lookalike_only(monkeypatch) -> None:
    # enable_network_tools is forced off by the autouse fixture, so no WHOIS/DNS.
    result = domain_check(domain="flipcart.top")
    assert result.status == "ok"
    assert any(e["signal"] == "lookalike_match" for e in result.evidence)
    # no network-derived signals when offline
    assert not any(e["signal"] in {"domain_age_days", "no_mx"} for e in result.evidence)


def test_tool_offline_clean_domain_no_evidence() -> None:
    result = domain_check(domain="google.com")
    assert result.status == "ok"
    assert result.evidence == []
