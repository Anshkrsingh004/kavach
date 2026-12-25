"""Persistence layer tests, against an in-memory SQLite DB (no Postgres needed)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import timedelta

import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from kavach.persistence import repository as repo
from kavach.persistence.models import AuditLog, Base


@pytest.fixture
def session() -> Iterator[Session]:
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as s:
        yield s


def test_create_and_get_case(session: Session) -> None:
    repo.create_case(session, {"case_id": "c1", "channel": "telegram", "lang": "hi"})
    case = repo.get_case(session, "c1")
    assert case is not None
    assert case.channel == "telegram"
    assert case.retention_expires_at > case.created_at


def test_audit_payload_is_redacted(session: Session) -> None:
    repo.create_case(session, {"case_id": "c2"})
    repo.append_audit(
        session,
        "c2",
        node="act",
        event="tool:x",
        payload={"note": "call 9876543210 or email hr@acme.in"},
    )
    row = session.scalars(select(AuditLog).where(AuditLog.case_id == "c2")).one()
    blob = str(row.payload_json)
    assert "9876543210" not in blob
    assert "hr@acme.in" not in blob


def test_save_report_redacts_and_sets_risk(session: Session) -> None:
    repo.create_case(session, {"case_id": "c3"})
    repo.save_report(
        session,
        "c3",
        report={"risk_level": "high_risk", "note": "sender 9998887776"},
        risk_level="high_risk",
    )
    case = repo.get_case(session, "c3")
    assert case is not None and case.risk_level == "high_risk"
    assert "9998887776" not in str(case.report_json)


def test_persist_investigation_writes_case_and_audit(session: Session) -> None:
    final = {
        "case_id": "c4",
        "channel": "api",
        "lang": "en",
        "status": "done",
        "risk_level": "high_risk",
        "report": {"ok": 1},
        "tool_calls": [
            {"tool": "doc_red_flags", "args": {"key": "doc_red_flags"}, "status": "ok"},
            {"tool": "domain_check", "args": {"key": "domain_check:x.in"}, "status": "ok"},
        ],
    }
    repo.persist_investigation(session, final)
    case = repo.get_case(session, "c4")
    assert case is not None and case.risk_level == "high_risk"
    audits = session.scalars(select(AuditLog).where(AuditLog.case_id == "c4")).all()
    assert len(audits) == 2


def test_purge_expired(session: Session) -> None:
    repo.create_case(session, {"case_id": "old"})
    old = repo.get_case(session, "old")
    assert old is not None
    old.retention_expires_at = old.created_at - timedelta(days=1)  # already expired
    session.commit()
    repo.create_case(session, {"case_id": "fresh"})

    removed = repo.purge_expired(session)
    assert removed == 1
    assert repo.get_case(session, "old") is None
    assert repo.get_case(session, "fresh") is not None
