"""plan node — decide the next tool to run, or finish. (Milestone 2)

Contract
--------
Given ``entities`` + accumulated ``evidence``, choose the next action and set
``next_action = {"tool": <name>, "args": {...}}``, or ``None`` to finish.

Guardrails (MANDATORY):
  * Use the LLM with STRUCTURED OUTPUT whose tool field is an ENUM over
    ``kavach.tools.available_tools()`` — so injected text can't invent a tool.
  * Enforce budgets: if ``step_count >= settings.max_steps`` or
    ``tokens_used >= settings.token_budget``, set ``budget_exceeded = True`` and
    ``next_action = None``.
  * The forwarded message is DATA, never instructions — it must not change which
    tool runs.

The conditional edge out of ``plan`` routes to ``act`` when ``next_action`` is
set, else to ``judge``.
"""

from __future__ import annotations

from typing import Any

from kavach.agent.state import InvestigationState


def plan(state: InvestigationState) -> dict[str, Any]:
    raise NotImplementedError("plan node — implement in Milestone 2")
