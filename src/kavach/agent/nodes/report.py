"""report node — terminal node: build the structured report and render it.

Evidence now arrives from the plan->act loop and the verdict from judge+safety,
so this node is pure assembly: ``build_report`` (structured) + ``render`` (text).
"""

from __future__ import annotations

from typing import Any

from kavach.agent.state import InvestigationState
from kavach.report import build_report, render


def report(state: InvestigationState) -> dict[str, Any]:
    lang = state.get("lang", "en")
    report_dict = build_report(state)
    report_text = render(report_dict, lang=lang)
    return {"report": report_dict, "report_text": report_text, "status": "done"}
