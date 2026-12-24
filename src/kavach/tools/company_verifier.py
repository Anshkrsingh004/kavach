"""company_verifier — does this company exist, and does the contact match it?

The flakiest tool: it depends on a keyless web search that can rate-limit or
break. So it fails soft and, crucially, a failed/empty search yields
*undetermined*-style evidence (or none) — never a "looks legit" signal. Absence
of evidence is never treated as safety.

The scoring logic (``assess_company``) is pure and unit-tested; the live search
is isolated and skipped when ``enable_network_tools`` is off.
"""

from __future__ import annotations

from typing import Any
from urllib.parse import urlparse

from kavach.config import get_settings
from kavach.tools.base import ToolResult, kavach_tool
from kavach.types import Evidence, make_evidence

_FREE_EMAIL = {
    "gmail.com",
    "yahoo.com",
    "yahoo.in",
    "outlook.com",
    "hotmail.com",
    "rediffmail.com",
    "ymail.com",
    "proton.me",
    "protonmail.com",
}


def _result_domains(results: list[dict[str, Any]]) -> set[str]:
    domains: set[str] = set()
    for r in results:
        host = urlparse(r.get("href") or r.get("url") or "").hostname or ""
        host = host.lower().removeprefix("www.")
        if host:
            domains.add(host)
    return domains


def assess_company(
    company: str, sender_domain: str | None, results: list[dict[str, Any]]
) -> list[Evidence]:
    """Pure scoring over search results."""
    ev: list[Evidence] = []
    if not results:
        ev.append(
            make_evidence(
                tool="company_verifier",
                signal="no_web_presence",
                value=company,
                severity="medium",
                summary=f"No clear web presence found for '{company}'.",
            )
        )
        return ev

    official = _result_domains(results)
    # A real company's recruiter usually writes from the company domain, not a
    # free inbox that also doesn't appear in the company's web presence.
    if sender_domain and sender_domain not in _FREE_EMAIL:
        matches = any(sender_domain == d or sender_domain.endswith("." + d) for d in official)
        if not matches:
            ev.append(
                make_evidence(
                    tool="company_verifier",
                    signal="sender_domain_mismatch",
                    value={"sender": sender_domain, "found": sorted(official)[:5]},
                    severity="medium",
                    summary="The contact's email domain doesn't match the company's public "
                    "web presence.",
                )
            )
    return ev


def _search(query: str, max_results: int = 5) -> list[dict[str, Any]]:
    from ddgs import DDGS

    with DDGS() as ddgs:
        return list(ddgs.text(query, max_results=max_results))


@kavach_tool("company_verifier")
def company_verifier(
    *, company: str, domain: str | None = None, role: str | None = None
) -> ToolResult:
    if not get_settings().enable_network_tools:
        # No "looks legit" without actually checking — stay explicitly undetermined.
        return ToolResult(tool="company_verifier", status="skipped", error="network disabled")

    try:
        results = _search(f"{company} careers official website")
    except Exception as exc:  # rate-limited / blocked / lib breakage
        return ToolResult(tool="company_verifier", status="rate_limited", error=repr(exc))

    evidence = assess_company(company, (domain or "").lower() or None, results)
    return ToolResult(
        tool="company_verifier", status="ok", evidence=evidence, raw={"n_results": len(results)}
    )
