"""Run one investigation end to end — the entry point every interface shares.

``investigate`` compiles + invokes the graph. ``run_and_persist`` wraps it with a
durable checkpointer and best-effort persistence (a DB hiccup must not stop the
user getting their report), and is what the API background task and the Telegram
bot both call.
"""

from __future__ import annotations

import logging
from typing import Any

from kavach.agent import compile_graph
from kavach.agent.state import InvestigationState

logger = logging.getLogger(__name__)


def investigate(state: InvestigationState, *, checkpointer: Any | None = None) -> dict[str, Any]:
    graph = compile_graph(checkpointer)
    result: dict[str, Any] = graph.invoke(
        state, config={"configurable": {"thread_id": state["case_id"]}}
    )
    return result


def _persist(state: InvestigationState, final: dict[str, Any]) -> None:
    from kavach.persistence import repository as repo
    from kavach.persistence.db import get_sessionmaker

    with get_sessionmaker()() as session:
        if repo.get_case(session, state["case_id"]) is None:
            repo.create_case(session, dict(state))
        for call in final.get("tool_calls", []):
            repo.append_audit(
                session,
                state["case_id"],
                node="act",
                event=f"tool:{call.get('tool')}",
                payload={"status": call.get("status"), "key": call.get("args", {}).get("key")},
            )
        repo.save_report(
            session,
            state["case_id"],
            report=final.get("report", {}),
            risk_level=final.get("risk_level", "undetermined"),
            status=final.get("status", "done"),
        )


def run_and_persist(state: InvestigationState) -> dict[str, Any]:
    """Run with a durable checkpointer and persist the result (best-effort)."""
    from kavach.persistence.checkpointer import checkpointer_context

    with checkpointer_context() as checkpointer:
        final = investigate(state, checkpointer=checkpointer)
    try:
        _persist(state, final)
    except Exception:  # persistence is secondary — never block the user's report
        logger.warning("persisting case %s failed", state.get("case_id"), exc_info=True)
    return final
