"""act node — run the tool chosen by ``plan``, append its evidence. (Milestone 2)

Contract
--------
  * Read ``state["next_action"] = {"tool", "args"}``.
  * Dispatch via ``kavach.tools.dispatch(tool, args)`` (allowlist-enforced).
  * Append ``result.evidence`` and an audit ``ToolCall`` (with redacted args),
    and increment ``step_count``.
  * Never raise — the tool contract already normalizes failures to a ToolResult.

Routes back to ``plan``.
"""

from __future__ import annotations

from typing import Any

from kavach.agent.state import InvestigationState


def act(state: InvestigationState) -> dict[str, Any]:
    raise NotImplementedError("act node — implement in Milestone 2")
