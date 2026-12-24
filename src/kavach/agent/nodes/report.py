"""report node — M1 walking-skeleton terminal node.

M1 behavior: run the one pure-Python tool (doc_red_flags), derive a verdict with
the simple heuristic in ``report.builder.assess_risk``, and render the report.

TODO(ansh/M2): strip the direct tool call out of here. Once the plan->act loop
feeds ``evidence`` and the judge+safety nodes set ``risk_level``, this node only
builds + renders the already-decided report.
"""

from __future__ import annotations

from typing import Any

from kavach.agent.state import InvestigationState
from kavach.report import build_report, render
from kavach.tools import dispatch
from kavach.types import ToolCall


def report(state: InvestigationState) -> dict[str, Any]:
    text = state.get("extracted_text", "")
    lang = state.get("lang", "en")

    result = dispatch("doc_red_flags", {"text": text, "lang": lang})

    # Combine prior evidence (none yet in M1) with this run's for the verdict.
    combined = {**state, "evidence": [*state.get("evidence", []), *result.evidence]}
    report_dict = build_report(combined)
    report_text = render(report_dict, lang=lang)

    audit = ToolCall(
        tool=result.tool,
        args={"text": "<redacted>"},  # never store raw message text in the audit trail
        status=result.status,
        latency_ms=result.latency_ms,
    )

    return {
        "evidence": result.evidence,  # additive reducer appends to state
        "tool_calls": [audit],  # additive reducer appends to state
        "risk_level": report_dict["risk_level"],
        "risk_rationale": report_dict["risk_rationale"],
        "confidence": report_dict["confidence"],
        "report": report_dict,
        "report_text": report_text,
        "status": "done",
    }
