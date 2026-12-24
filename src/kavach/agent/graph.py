"""Wire the nodes into a LangGraph ``StateGraph`` and compile it.

M1 is the walking skeleton: ``ingest -> extract -> report`` on an in-memory
checkpointer. The commented block in ``build_graph`` shows exactly where the
Milestone-2 controller loop plugs in.
"""

from __future__ import annotations

from typing import Any

from langgraph.graph import END, START, StateGraph

try:  # name settled as InMemorySaver; keep a fallback for older wheels
    from langgraph.checkpoint.memory import InMemorySaver
except ImportError:  # pragma: no cover
    from langgraph.checkpoint.memory import MemorySaver as InMemorySaver

from kavach.agent.nodes import extract, ingest, report
from kavach.agent.state import InvestigationState


def build_graph() -> StateGraph:
    """Build (but don't compile) the investigation graph."""
    g = StateGraph(InvestigationState)
    g.add_node("ingest", ingest)
    g.add_node("extract", extract)
    g.add_node("report", report)

    g.add_edge(START, "ingest")
    g.add_edge("ingest", "extract")
    g.add_edge("extract", "report")
    g.add_edge("report", END)

    # TODO(ansh/M2): replace the single extract->report edge with the controller
    # loop and swap the checkpointer for AsyncPostgresSaver:
    #
    #   g.add_node("plan", plan); g.add_node("act", act)
    #   g.add_node("judge", judge); g.add_node("safety", safety)
    #   g.add_edge("extract", "plan")
    #   g.add_conditional_edges("plan", route_after_plan, {"act": "act", "judge": "judge"})
    #   g.add_edge("act", "plan")
    #   g.add_edge("judge", "safety"); g.add_edge("safety", "report")
    return g


def compile_graph(checkpointer: Any | None = None) -> Any:
    """Compile the graph. Defaults to an in-memory checkpointer (M1);
    pass an AsyncPostgresSaver in M2 for durable, resumable runs."""
    return build_graph().compile(checkpointer=checkpointer or InMemorySaver())
