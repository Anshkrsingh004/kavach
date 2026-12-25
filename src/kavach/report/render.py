"""Render the structured report into user-facing text (EN or HI).

SAFETY INVARIANT (enforced + tested): a rendered report never asserts a message
is *safe*. The most reassuring verdict is "no red flags found", always paired with
the "verify directly with the company" advisory and the reporting channels.
"""

from __future__ import annotations

from typing import Any

from kavach.report.i18n import SEVERITY_EMOJI, localize_summary, t


def render(report: dict[str, Any], lang: str = "en") -> str:
    """Render ``report`` (from ``build_report``) to plain text in ``lang`` (en|hi)."""
    lang = lang if lang in {"en", "hi"} else "en"
    level: str = report["risk_level"]
    lines: list[str] = [t(lang, f"header.{level}")]

    by_sev = report.get("evidence_by_severity", {})
    if by_sev:
        lines += ["", t(lang, "what_we_found")]
        for sev in ("high", "medium", "low", "info"):
            for ev in by_sev.get(sev, []):
                emoji = SEVERITY_EMOJI.get(sev, "•")
                summary = localize_summary(lang, ev)
                src = f"  ({t(lang, 'source')}: {ev['source']})" if ev.get("source") else ""
                lines.append(f"  {emoji} {summary}{src}")

    sources = report.get("sources", [])
    if sources:
        lines += ["", t(lang, "sources_checked")]
        lines += [f"  - {s}" for s in sources]

    lines += ["", t(lang, "advisory")]
    lines += ["", t(lang, "report_intro")]
    lines += [f"  - {t(lang, 'channel.cybercrime')}", f"  - {t(lang, 'channel.helpline')}"]
    return "\n".join(lines)
