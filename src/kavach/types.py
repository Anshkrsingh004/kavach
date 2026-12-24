"""Core data contracts shared across the agent, tools, and reports.

These are intentionally kept here (not in ``agent/state.py``) so that both the
LangGraph state (Ansh's code) and the tool layer can import them without a
circular dependency. Keep this module dependency-free and stable — lots of code
imports from it.
"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any, Literal, TypedDict

# --- controlled vocabularies ------------------------------------------------

Severity = Literal["info", "low", "medium", "high"]

# SAFETY INVARIANT: there is deliberately no "safe" value. The agent may only
# conclude that red flags were found (to some degree) or that none were found
# (which still carries a "verify directly" advisory) — never that something is safe.
RiskLevel = Literal[
    "high_risk",
    "some_red_flags",
    "no_red_flags_found",
    "undetermined",
]

# Runtime-checkable set of the allowed verdicts (the safety node validates against it).
RISK_LEVELS: frozenset[str] = frozenset(
    {"high_risk", "some_red_flags", "no_red_flags_found", "undetermined"}
)

ToolStatus = Literal["ok", "error", "timeout", "rate_limited", "skipped"]


# --- structured payloads ----------------------------------------------------


class Entities(TypedDict, total=False):
    """Entities extracted from the forwarded message."""

    company_name: str | None
    emails: list[str]
    domains: list[str]
    links: list[str]
    phone_numbers: list[str]
    money_demanded: str | None  # e.g. "₹5000 security deposit"
    job_title: str | None
    raw_sender: str | None


class Evidence(TypedDict):
    """A single machine- and human-readable finding produced by a tool/node."""

    tool: str
    signal: str  # stable machine key, e.g. "domain_age_days"
    value: Any  # JSON-serializable
    severity: Severity
    summary: str  # human-readable, shown in the report
    source: str | None  # provenance (URL / advisory), if any
    ts: str  # ISO-8601 UTC timestamp


class ToolCall(TypedDict):
    """An audit record of one tool invocation."""

    tool: str
    args: dict[str, Any]
    status: ToolStatus
    latency_ms: int


def utc_now_iso() -> str:
    """ISO-8601 UTC timestamp, used for evidence/audit records."""
    return datetime.now(UTC).isoformat()


def make_evidence(
    *,
    tool: str,
    signal: str,
    value: Any,
    severity: Severity,
    summary: str,
    source: str | None = None,
) -> Evidence:
    """Convenience constructor that stamps the timestamp for you."""
    return Evidence(
        tool=tool,
        signal=signal,
        value=value,
        severity=severity,
        summary=summary,
        source=source,
        ts=utc_now_iso(),
    )
