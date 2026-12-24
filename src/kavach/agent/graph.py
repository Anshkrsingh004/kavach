"""Wire the nodes into the LangGraph investigation graph and compile it.

    START -> ingest -> extract -> plan
    plan --(next_action?)--> act | judge
    act -> plan                         (gather-evidence loop)
    judge -> safety -> report -> END

M2 compiles with an in-memory checkpointer by default; pass an AsyncPostgresSaver
(Milestone 2e) for durable, resumable runs keyed by ``thread_id`` (= case_id).
"""

from __future__ import annotations

from typing import Any, Literal

from langgraph.graph import END, START, StateGraph

try:
    from langgraph.checkpoint.memory import InMemorySaver
except ImportError:  # pragma: no cover
    from langgraph.checkpoint.memory import MemorySaver as InMemorySaver

from kavach.agent.nodes import act, extract, ingest, judge, plan, report, safety
from kavach.agent.state import InvestigationState


def _route_after_plan(state: InvestigationState) -> Literal["act", "judge"]:
    """Run the chosen tool, or stop gathering and judge."""
    return "act" if state.get("next_action") else "judge"


def build_graph() -> StateGraph:
    g = StateGraph(InvestigationState)
    g.add_node("ingest", ingest)
    g.add_node("extract", extract)
    g.add_node("plan", plan)
    g.add_node("act", act)
    g.add_node("judge", judge)
    g.add_node("safety", safety)
    g.add_node("report", report)

    g.add_edge(START, "ingest")
    g.add_edge("ingest", "extract")
    g.add_edge("extract", "plan")
    g.add_conditional_edges("plan", _route_after_plan, {"act": "act", "judge": "judge"})
    g.add_edge("act", "plan")
    g.add_edge("judge", "safety")
    g.add_edge("safety", "report")
    g.add_edge("report", END)
    return g


def compile_graph(checkpointer: Any | None = None) -> Any:
    return build_graph().compile(checkpointer=checkpointer or InMemorySaver())
