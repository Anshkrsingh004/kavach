"""safety node — final guardrail before the report. (Milestone 2)

Contract
--------
  * Enforce the SAFETY INVARIANT on the verdict (no "safe"; downgrade/annotate if
    a downstream step ever produced one).
  * Surface prompt-injection: if ``injection_detected`` (heuristics in ingest/
    extract) or the text contains agent-directed instructions, add a
    ``safety_notes`` entry and ensure those instructions had no effect on routing.
  * Attach the standing advisory ("verify directly with the company"). Runs
    between ``judge`` and ``report``.
"""

from __future__ import annotations

from typing import Any

from kavach.agent.state import InvestigationState


def safety(state: InvestigationState) -> dict[str, Any]:
    raise NotImplementedError("safety node — implement in Milestone 2")
