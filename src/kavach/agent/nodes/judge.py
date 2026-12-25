"""judge node — turn accumulated evidence into a risk verdict.

Deterministic on purpose: the verdict is derived from the evidence severities
(``report.builder.assess_risk``), so it's auditable and free — the LLM's job was
to decide *which* evidence to gather, not to grade it.

SAFETY INVARIANT in action: if a check we *attempted* failed AND nothing was
found, the result is ``undetermined`` — absence of evidence is never a clean
bill of health. ("skipped" is a deliberate non-run — a disabled/not-applicable
tool — so it doesn't by itself force undetermined.)
"""

from __future__ import annotations

from typing import Any

from kavach.agent.state import InvestigationState
from kavach.report import assess_risk

_INCOMPLETE = {"error", "timeout", "rate_limited"}


def judge(state: InvestigationState) -> dict[str, Any]:
    evidence = state.get("evidence", []) or []
    level, rationale, confidence = assess_risk(evidence)

    tool_calls = state.get("tool_calls", []) or []
    had_failures = any(tc.get("status") in _INCOMPLETE for tc in tool_calls)

    notes: list[str] = []
    if state.get("budget_exceeded"):
        notes.append("Investigation stopped at the step/token budget; evidence may be incomplete.")

    # Don't let "we didn't find anything" stand when checks couldn't actually run.
    if level == "no_red_flags_found" and (had_failures or state.get("budget_exceeded")):
        level = "undetermined"
        rationale = (
            "Some checks could not complete, so the result is undetermined — "
            "this is not a clean result."
        )
        confidence = min(confidence, 0.3)

    if notes:
        rationale = f"{rationale} {' '.join(notes)}".strip()

    return {"risk_level": level, "risk_rationale": rationale, "confidence": confidence}
