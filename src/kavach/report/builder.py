"""Assemble the structured report dict from investigation state.

Keep this layer *data-only* (no text formatting — that's ``render.py``). The
structured report is also what gets persisted and what the eval harness reads.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from kavach.types import Evidence, RiskLevel, Severity

# National Cyber Crime reporting channels (India) — shown in every report.
REPORT_CHANNELS = [
    "File a complaint at https://cybercrime.gov.in",
    "Call the national cybercrime helpline: 1930",
]

_SEVERITY_ORDER: list[Severity] = ["high", "medium", "low", "info"]


def assess_risk(evidence: list[Evidence]) -> tuple[RiskLevel, str, float]:
    """Map accumulated evidence to a risk level.

    NOTE (M1): this is a simple severity-max heuristic living here so the walking
    skeleton can produce a verdict. In Milestone 2 the real decision moves to the
    ``judge`` node (severity-*weighted*, not just max) — but the SAFETY INVARIANT
    is permanent: this never returns a "safe" verdict.
    """
    sev = {e["severity"] for e in evidence}
    highs = [e for e in evidence if e["severity"] == "high"]
    meds = [e for e in evidence if e["severity"] == "medium"]

    if "high" in sev:
        level: RiskLevel = "high_risk"
        why = f"{len(highs)} high-severity red flag(s) found: " + ", ".join(
            e["signal"] for e in highs
        )
        conf = 0.85
    elif "medium" in sev:
        level = "some_red_flags"
        why = f"{len(meds)} medium-severity red flag(s) found: " + ", ".join(
            e["signal"] for e in meds
        )
        conf = 0.6
    elif "low" in sev:
        level = "some_red_flags"
        why = "Only low-severity signals found; treat with caution."
        conf = 0.4
    else:
        level = "no_red_flags_found"
        why = "No red flags were detected by the checks that ran."
        conf = 0.3
    return level, why, conf


def _group_by_severity(evidence: list[Evidence]) -> dict[str, list[Evidence]]:
    grouped: dict[str, list[Evidence]] = {s: [] for s in _SEVERITY_ORDER}
    for e in evidence:
        grouped.setdefault(e["severity"], []).append(e)
    return {k: v for k, v in grouped.items() if v}


def build_report(state: Mapping[str, Any]) -> dict[str, Any]:
    """Turn investigation state into the structured report dict."""
    evidence: list[Evidence] = state.get("evidence", [])
    risk_level = state.get("risk_level")
    rationale = state.get("risk_rationale")
    confidence = state.get("confidence")
    if risk_level is None:
        risk_level, rationale, confidence = assess_risk(evidence)

    sources: set[str] = set()
    for e in evidence:
        src = e.get("source")
        if src:
            sources.add(src)

    return {
        "case_id": state.get("case_id"),
        "lang": state.get("lang", "en"),
        "risk_level": risk_level,
        "risk_rationale": rationale,
        "confidence": confidence,
        "entities": state.get("entities", {}),
        "evidence": evidence,
        "evidence_by_severity": _group_by_severity(evidence),
        "sources": sorted(sources),
        "report_channels": REPORT_CHANNELS,
    }
