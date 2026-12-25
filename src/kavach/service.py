"""Run one investigation end to end.

The single entry point shared by every interface (API, Telegram bot, CLI, eval):
compile the graph and invoke it with the case id as the LangGraph thread id. The
optional checkpointer makes the run durable/resumable (wired by the app in M3).
"""

from __future__ import annotations

from typing import Any

from kavach.agent import compile_graph
from kavach.agent.state import InvestigationState


def investigate(state: InvestigationState, *, checkpointer: Any | None = None) -> dict[str, Any]:
    graph = compile_graph(checkpointer)
    result: dict[str, Any] = graph.invoke(
        state, config={"configurable": {"thread_id": state["case_id"]}}
    )
    return result
