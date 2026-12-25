"""Case CRUD + audit logging, with PII redaction on everything persisted.

The agent's in-memory state may hold raw values (it needs them to investigate),
but anything written here is redacted first (``kavach.ingest.pii.redact``), so the
database and audit trail never store phone numbers, emails, or Aadhaar numbers in
the clear — including any that leaked into evidence summaries/values.
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from kavach.config import get_settings
from kavach.ingest.pii import redact
from kavach.persistence.models import AuditLog, Case


def _utcnow() -> datetime:
    """Naive UTC (matches the DateTime columns; avoids tz-compare issues on SQLite)."""
    return datetime.now(UTC).replace(tzinfo=None)


def _redact(value: Any) -> Any:
    """Recursively redact strings inside dicts/lists before persisting."""
    if isinstance(value, str):
        return redact(value)
    if isinstance(value, dict):
        return {k: _redact(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_redact(v) for v in value]
    return value


def create_case(session: Session, state: dict[str, Any]) -> Case:
    now = _utcnow()
    case = Case(
        id=state["case_id"],
        channel=state.get("channel", "api"),
        lang=state.get("lang", "en"),
        created_at=now,
        status=state.get("status", "running"),
        retention_expires_at=now + timedelta(days=get_settings().retention_days),
    )
    session.add(case)
    session.commit()
    return case


def save_report(
    session: Session, case_id: str, *, report: dict[str, Any], risk_level: str, status: str = "done"
) -> None:
    case = session.get(Case, case_id)
    if case is None:
        return
    case.report_json = _redact(report)
    case.risk_level = risk_level
    case.status = status
    session.commit()


def append_audit(
    session: Session, case_id: str, *, node: str, event: str, payload: dict[str, Any] | None = None
) -> None:
    session.add(
        AuditLog(
            case_id=case_id,
            node=node,
            event=event,
            payload_json=_redact(payload or {}),
            ts=_utcnow(),
        )
    )
    session.commit()


def get_case(session: Session, case_id: str) -> Case | None:
    return session.get(Case, case_id)


def persist_investigation(session: Session, final_state: dict[str, Any]) -> Case:
    """One call to record a finished investigation: case row, one audit entry per
    tool call (PII-free keys), and the redacted final report."""
    case = create_case(session, final_state)
    for call in final_state.get("tool_calls", []) or []:
        append_audit(
            session,
            case.id,
            node="act",
            event=f"tool:{call.get('tool')}",
            payload={"status": call.get("status"), "key": call.get("args", {}).get("key")},
        )
    save_report(
        session,
        case.id,
        report=final_state.get("report", {}),
        risk_level=final_state.get("risk_level", "undetermined"),
        status=final_state.get("status", "done"),
    )
    return case


def purge_expired(session: Session, *, now: datetime | None = None) -> int:
    """Delete cases past their retention window (and their audit rows). Returns the
    number of cases removed."""
    cutoff = now or _utcnow()
    expired_ids = list(session.scalars(select(Case.id).where(Case.retention_expires_at < cutoff)))
    if expired_ids:
        session.execute(delete(AuditLog).where(AuditLog.case_id.in_(expired_ids)))
        session.execute(delete(Case).where(Case.id.in_(expired_ids)))
        session.commit()
    return len(expired_ids)
