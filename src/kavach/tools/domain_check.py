"""domain_check — WHOIS age + DNS (MX/SPF/DMARC) + look-alike detection.

STATUS: stub (Milestone 2). Not yet in the registry allowlist.

Contract
--------
Input (kwargs):   domain: str            # bare domain, e.g. "acme-careers.in"
Returns:          ToolResult with evidence such as:
    domain_age_days  (high if < 90)      value=int
    no_mx            (medium)            value=bool
    spf_missing      (low)               value=bool
    lookalike_match  (high)              value={"brand": "...", "score": 0.xx}

Failure behavior: WHOIS is frequently blocked/empty per-TLD → return
status="rate_limited" or partial, but STILL emit DNS + look-alike signals.
Cache results (domains change rarely). 10s timeout. Never raise.

TODO(ansh): implement with `python-whois`, `dnspython`, and `rapidfuzz` +
homoglyph normalization against a curated brand list. Import those libs *inside*
the function so the package imports without the `tools` extra installed.
"""

from __future__ import annotations

from kavach.tools.base import ToolResult, kavach_tool


@kavach_tool("domain_check")
def domain_check(*, domain: str) -> ToolResult:
    return ToolResult(tool="domain_check", status="skipped", error="not implemented (M2)")
