from __future__ import annotations

from kavach.tools.link_analyzer import analyze_url, is_safe_to_fetch, link_analyzer


def _signals(url: str) -> set[str]:
    return {e["signal"] for e in analyze_url(url)}


def test_flags_multiple_url_risks() -> None:
    sigs = _signals("http://login@bit.ly/offer")
    assert "no_https" in sigs
    assert "credential_in_url" in sigs
    assert "shortener" in sigs


def test_suspicious_tld_and_ip_host() -> None:
    assert "suspicious_tld" in _signals("https://careers-acme.top/apply")
    assert "ip_host" in _signals("http://203.0.113.9/offer")


def test_clean_https_url_has_no_signals() -> None:
    assert analyze_url("https://careers.zoho.com/jobs/123") == []


def test_ssrf_guard_blocks_internal_and_nonhttp() -> None:
    assert is_safe_to_fetch("http://169.254.169.254/latest/meta-data") is False  # cloud metadata
    assert is_safe_to_fetch("http://127.0.0.1/") is False
    assert is_safe_to_fetch("http://localhost/admin") is False
    assert is_safe_to_fetch("file:///etc/passwd") is False
    assert is_safe_to_fetch("https://example.com/") is True


def test_tool_returns_ok_and_never_raises() -> None:
    result = link_analyzer(url="http://203.0.113.9/offer")
    assert result.status == "ok"
    assert result.tool == "link_analyzer"
    assert any(e["signal"] == "ip_host" for e in result.evidence)
