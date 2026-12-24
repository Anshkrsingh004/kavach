"""The tool allowlist and dispatcher.

SECURITY: this registry is the *only* way the agent runs a tool. The planner's
chosen tool name is validated against these keys, so adversarial text inside a
forwarded message cannot make the agent invoke anything that isn't listed here.
"""

from __future__ import annotations

from typing import Any

from kavach.tools.base import ToolFn, ToolResult
from kavach.tools.doc_red_flags import doc_red_flags

# The allowlist. Add M2 tools here as they're implemented:
#   from kavach.tools.domain_check import domain_check
#   from kavach.tools.link_analyzer import link_analyzer
#   from kavach.tools.company_verifier import company_verifier
#   from kavach.tools.scam_pattern_rag import scam_pattern_rag
_REGISTRY: dict[str, ToolFn] = {
    "doc_red_flags": doc_red_flags,
}


def available_tools() -> list[str]:
    """Names the agent is allowed to call, sorted."""
    return sorted(_REGISTRY)


def get_tool(name: str) -> ToolFn:
    try:
        return _REGISTRY[name]
    except KeyError:
        raise KeyError(f"tool {name!r} not in allowlist {available_tools()}") from None


def dispatch(name: str, args: dict[str, Any]) -> ToolResult:
    """Validate ``name`` against the allowlist and run it with ``args``."""
    return get_tool(name)(**args)
