"""Render the structured report into user-facing text.

SAFETY INVARIANT (enforced here and tested): a rendered report must never assert
that a message is *safe*. The most reassuring verdict we emit is
"no red flags were found" — always paired with "this is not a guarantee; verify
directly with the company."

M1 renders English. Hindi (and richer formatting) land in Milestone 3; until
then ``lang="hi"`` renders the English body. TODO(ansh/M3): real HI i18n.
"""

from __future__ import annotations

from typing import Any

from kavach.types import RiskLevel

_SEVERITY_EMOJI = {"high": "🔴", "medium": "🟠", "low": "🟡", "info": "🔵"}

_RISK_HEADER: dict[RiskLevel, str] = {
    "high_risk": "🔴 HIGH RISK — strong signs this is a scam",
    "some_red_flags": "🟠 RED FLAGS FOUND — be careful",
    "no_red_flags_found": "🟡 NO RED FLAGS FOUND — but this is not a guarantee",
    "undetermined": "⚪ COULD NOT DETERMINE — not enough information",
}

# Shown on every report. The second sentence is what keeps us honest for the
# "no red flags" case.
_ADVISORY = (
    "This is an automated analysis, not a safety guarantee. Before sending any "
    "money or documents, verify directly with the company through its official "
    "website or careers page — not through links or numbers in the message."
)


def render(report: dict[str, Any], lang: str = "en") -> str:
    """Render ``report`` (from ``build_report``) to plain text."""
    lines: list[str] = []
    level: RiskLevel = report["risk_level"]

    lines.append(_RISK_HEADER.get(level, _RISK_HEADER["undetermined"]))
    if report.get("risk_rationale"):
        lines.append("")
        lines.append(report["risk_rationale"])

    by_sev = report.get("evidence_by_severity", {})
    if by_sev:
        lines.append("")
        lines.append("What we found:")
        for sev in ("high", "medium", "low", "info"):
            for e in by_sev.get(sev, []):
                emoji = _SEVERITY_EMOJI.get(sev, "•")
                src = f"  (source: {e['source']})" if e.get("source") else ""
                lines.append(f"  {emoji} {e['summary']}{src}")

    sources = report.get("sources", [])
    if sources:
        lines.append("")
        lines.append("Sources checked:")
        lines.extend(f"  - {s}" for s in sources)

    lines.append("")
    lines.append(_ADVISORY)

    lines.append("")
    lines.append("If you believe this is a scam:")
    lines.extend(f"  - {c}" for c in report.get("report_channels", []))

    return "\n".join(lines)
