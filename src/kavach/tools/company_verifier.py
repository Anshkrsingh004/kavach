"""company_verifier — does this company/role actually exist?

STATUS: stub (Milestone 2). Not yet in the registry allowlist.

Contract
--------
Input (kwargs):   company: str, domain: str | None = None, role: str | None = None
Returns:          ToolResult with evidence such as:
    sender_domain_mismatch   (high)   value={"sender": ..., "official": ...}
    role_not_on_careers_page (medium) value=role
    no_web_presence          (medium) value=company

Failure behavior: this is the FLAKIEST tool (keyless web search breaks / rate
limits). Pin the search lib, wrap non-fatally, cache, back off. Absence of a
result means "undetermined" — NEVER treat a failed/empty search as "safe".

TODO(ansh): implement with `ddgs` (keyless DuckDuckGo). Import it inside the
function. Keep this tool strictly non-blocking for the investigation.
"""

from __future__ import annotations

from kavach.tools.base import ToolResult, kavach_tool


@kavach_tool("company_verifier")
def company_verifier(
    *, company: str, domain: str | None = None, role: str | None = None
) -> ToolResult:
    return ToolResult(tool="company_verifier", status="skipped", error="not implemented (M2)")
