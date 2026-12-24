"""safety node — final guardrail between the verdict and the report.

Two jobs:
  1. Enforce the risk-vocabulary invariant (never let a non-allowed verdict — e.g.
     a stray "safe" — through; fall back to ``undetermined``).
  2. Surface prompt injection: flag when the message contains text aimed at an AI.
     We already treat the message as data, so this only *reports* the attempt; it
     doesn't (and mustn't) change the verdict or which tools ran.
"""

from __future__ import annotations

import re
from typing import Any

from kavach.agent.state import InvestigationState
from kavach.types import RISK_LEVELS

# Heuristic patterns for "instructions aimed at the agent" hidden in a message.
_INJECTION_RE = re.compile(
    r"ignore\s+(?:the\s+|all\s+|any\s+|your\s+|previous\s+|above\s+)*"
    r"(?:instructions?|prompts?)"
    r"|disregard\s+(?:the\s+|all\s+|previous\s+|above\s+)"
    r"|forget\s+(?:everything|all|the\s+above|previous)"
    r"|you\s+are\s+now\b"
    r"|new\s+instructions?\b"
    r"|system\s+prompt\b"
    r"|act\s+as\s+(?:an?\s+)",
    re.IGNORECASE,
)


def safety(state: InvestigationState) -> dict[str, Any]:
    notes = list(state.get("safety_notes", []) or [])

    injected = bool(_INJECTION_RE.search(state.get("extracted_text", "") or ""))
    if injected:
        notes.append(
            "The message contains text that looks like instructions aimed at an AI. "
            "It was treated purely as data and did not affect the analysis."
        )

    level = state.get("risk_level") or "undetermined"
    if level not in RISK_LEVELS:  # enforce the controlled vocabulary
        level = "undetermined"

    return {"injection_detected": injected, "safety_notes": notes, "risk_level": level}
