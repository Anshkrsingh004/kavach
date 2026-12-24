"""act node — run the tool chosen by ``plan``, record evidence + audit, loop back.

Dispatch goes through the allowlist (``kavach.tools.dispatch``), so only
registered tools can run. The audit record stores a PII-free action *key*, never
the raw arguments (which may contain the message text / phone / email).
"""

from __future__ import annotations

from typing import Any

from kavach.agent.planning import action_key
from kavach.agent.state import InvestigationState
from kavach.tools import dispatch
from kavach.types import ToolCall


def act(state: InvestigationState) -> dict[str, Any]:
    action = state.get("next_action")
    if not action:  # nothing to do (shouldn't happen given the routing) — just loop back
        return {"next_action": None}

    result = dispatch(action["tool"], action["args"])

    audit = ToolCall(
        tool=result.tool,
        args={"key": action_key(action)},  # PII-free label, not the raw args
        status=result.status,
        latency_ms=result.latency_ms,
    )
    return {
        "evidence": result.evidence,  # additive reducer appends
        "tool_calls": [audit],  # additive reducer appends
        "step_count": state.get("step_count", 0) + 1,
        "next_action": None,
    }
