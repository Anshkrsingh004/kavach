from __future__ import annotations

from kavach.tools.company_verifier import assess_company, company_verifier


def test_no_results_means_no_web_presence() -> None:
    ev = assess_company("Totally Fake Co", "fakeco.in", [])
    assert [e["signal"] for e in ev] == ["no_web_presence"]


def test_sender_domain_mismatch_flagged() -> None:
    results = [{"href": "https://acme.com/careers"}, {"href": "https://linkedin.com/company/acme"}]
    ev = assess_company("Acme", "acme-hr-portal.in", results)
    assert any(e["signal"] == "sender_domain_mismatch" for e in ev)


def test_matching_sender_domain_not_flagged() -> None:
    results = [{"href": "https://acme.com/careers"}]
    ev = assess_company("Acme", "acme.com", results)
    assert ev == []


def test_tool_skipped_when_network_disabled() -> None:
    # autouse fixture disables network tools -> must NOT imply the company is legit.
    result = company_verifier(company="Acme", domain="acme.com")
    assert result.status == "skipped"
    assert result.evidence == []
