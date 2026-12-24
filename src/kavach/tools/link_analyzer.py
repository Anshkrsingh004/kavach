"""link_analyzer — rule-based URL signals + optional threat-feed lookup.

STATUS: stub (Milestone 2). Not yet in the registry allowlist.

Contract
--------
Input (kwargs):   url: str
Returns:          ToolResult with evidence such as:
    in_threat_feed   (high)    value=feed name          source=feed URL
    no_https         (medium)  value=bool
    suspicious_tld   (low-med) value=".top"
    shortener        (low-med) value="bit.ly"
    redirect_chain   (info)    value=[url, url, ...]

Failure behavior: NEVER render/execute the page. Optional redirect check is
HEAD-only. Threat feed (OpenPhish/URLhaus, locally cached) is optional → fall
back to rules. Never raise.

SECURITY: guard against SSRF — refuse private/loopback/link-local IPs and
non-http(s) schemes (file://, gopher://, ...) before any network call.

TODO(ansh): implement the rules first (pure-Python, deterministic, testable),
then layer the optional cached-feed lookup. Verify feed licensing before bundling.
"""

from __future__ import annotations

from kavach.tools.base import ToolResult, kavach_tool


@kavach_tool("link_analyzer")
def link_analyzer(*, url: str) -> ToolResult:
    return ToolResult(tool="link_analyzer", status="skipped", error="not implemented (M2)")
