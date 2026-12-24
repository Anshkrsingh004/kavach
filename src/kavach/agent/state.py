"""LangGraph state schema for an investigation.

This is the scaffolded *contract* agreed in docs/PLAN.md. You own evolving it as
the agent grows — just keep the additive-reducer fields additive (nodes in the
plan->act loop append to them across iterations) and keep the risk vocabulary
free of any "safe" value (see ``kavach.types.RiskLevel``).
"""

from __future__ import annotations

import uuid
from operator import add
from typing import Annotated, Any, Literal, TypedDict

from kavach.types import Entities, Evidence, RiskLevel, ToolCall


class InvestigationState(TypedDict, total=False):
    # --- inputs ---
    case_id: str
    channel: Literal["telegram", "web", "api"]
    lang: Literal["en", "hi"]
    raw_input: dict[str, Any]  # {text, image_paths, pdf_paths, url}

    # --- ingest / entities ---
    extracted_text: str
    ocr_meta: dict[str, Any]
    entities: Entities

    # --- plan -> act loop (M2) ---
    next_action: dict[str, Any] | None  # {"tool": str, "args": {...}} | None == finish
    step_count: int
    tokens_used: int
    budget_exceeded: bool
    tool_calls: Annotated[list[ToolCall], add]
    evidence: Annotated[list[Evidence], add]

    # --- decision ---
    risk_level: RiskLevel
    risk_rationale: str
    confidence: float

    # --- safety / output / control ---
    safety_notes: list[str]
    injection_detected: bool
    report: dict[str, Any]
    report_text: str
    error: str | None
    status: Literal["running", "done", "error"]


def initial_state(
    *,
    text: str | None = None,
    url: str | None = None,
    image_paths: list[str] | None = None,
    pdf_paths: list[str] | None = None,
    channel: Literal["telegram", "web", "api"] = "api",
    lang: Literal["en", "hi"] = "en",
    case_id: str | None = None,
) -> InvestigationState:
    """Build a fresh state for one investigation. ``case_id`` doubles as the
    LangGraph checkpoint ``thread_id``."""
    return InvestigationState(
        case_id=case_id or uuid.uuid4().hex,
        channel=channel,
        lang=lang,
        raw_input={
            "text": text,
            "url": url,
            "image_paths": image_paths or [],
            "pdf_paths": pdf_paths or [],
        },
        step_count=0,
        tokens_used=0,
        budget_exceeded=False,
        tool_calls=[],
        evidence=[],
        safety_notes=[],
        injection_detected=False,
        status="running",
    )
