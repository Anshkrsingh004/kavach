"""Investigation endpoints: submit (async background task) and poll."""

from __future__ import annotations

import uuid
from typing import Any, Literal

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from pydantic import BaseModel

from kavach.agent import initial_state
from kavach.api.deps import require_api_key
from kavach.persistence import repository as repo
from kavach.persistence.checkpointer import checkpointer_context
from kavach.persistence.db import get_sessionmaker
from kavach.service import investigate as run_investigation

router = APIRouter()


class InvestigateRequest(BaseModel):
    text: str | None = None
    url: str | None = None
    lang: Literal["en", "hi"] = "en"


class InvestigateResponse(BaseModel):
    case_id: str
    status: str


def _run_and_persist(case_id: str, text: str | None, url: str | None, lang: str) -> None:
    """Background worker: run the investigation, then persist report + audit."""
    state = initial_state(
        case_id=case_id,
        text=text,
        url=url,
        lang=lang,  # type: ignore[arg-type]
        channel="api",
    )
    with checkpointer_context() as checkpointer:
        final = run_investigation(state, checkpointer=checkpointer)
    with get_sessionmaker()() as session:
        for call in final.get("tool_calls", []):
            repo.append_audit(
                session,
                case_id,
                node="act",
                event=f"tool:{call.get('tool')}",
                payload={"status": call.get("status"), "key": call.get("args", {}).get("key")},
            )
        repo.save_report(
            session,
            case_id,
            report=final.get("report", {}),
            risk_level=final.get("risk_level", "undetermined"),
            status=final.get("status", "done"),
        )


@router.post(
    "/investigate",
    response_model=InvestigateResponse,
    status_code=202,
    dependencies=[Depends(require_api_key)],
)
async def submit_investigation(
    req: InvestigateRequest, background: BackgroundTasks
) -> InvestigateResponse:
    if not (req.text or req.url):
        raise HTTPException(status_code=422, detail="provide 'text' and/or 'url'")

    case_id = uuid.uuid4().hex
    with get_sessionmaker()() as session:
        repo.create_case(
            session,
            {"case_id": case_id, "channel": "api", "lang": req.lang, "status": "running"},
        )
    background.add_task(_run_and_persist, case_id, req.text, req.url, req.lang)
    return InvestigateResponse(case_id=case_id, status="running")


@router.get("/cases/{case_id}", dependencies=[Depends(require_api_key)])
async def get_case(case_id: str) -> dict[str, Any]:
    with get_sessionmaker()() as session:
        case = repo.get_case(session, case_id)
        if case is None:
            raise HTTPException(status_code=404, detail="case not found")
        return {
            "case_id": case.id,
            "status": case.status,
            "risk_level": case.risk_level,
            "report": case.report_json,
        }
