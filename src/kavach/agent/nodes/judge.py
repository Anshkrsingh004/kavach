"""judge node — turn accumulated evidence into a risk verdict. (Milestone 2)

Contract
--------
  * Produce ``risk_level`` (``kavach.types.RiskLevel``), ``risk_rationale``,
    ``confidence`` from ``evidence`` — severity-*weighted*, not just the max.
  * SAFETY INVARIANT: never output a "safe" verdict. Absence of evidence (tools
    skipped / rate-limited / nothing found) is ``no_red_flags_found`` or
    ``undetermined`` — never a clean bill of health.
  * May use the LLM to summarize rationale, but the level must be defensible from
    the evidence (no hallucinated findings).
"""

from __future__ import annotations

from typing import Any

from kavach.agent.state import InvestigationState


def judge(state: InvestigationState) -> dict[str, Any]:
    raise NotImplementedError("judge node — implement in Milestone 2")
