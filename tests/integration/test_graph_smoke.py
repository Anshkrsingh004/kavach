"""End-to-end walking-skeleton test: run the compiled graph on a scam and a
genuine message. Uses no real LLM — M1 nodes are deterministic."""

from __future__ import annotations

from typing import Any

from kavach.agent import compile_graph, initial_state


def _run(text: str) -> dict[str, Any]:
    graph = compile_graph()
    state = initial_state(text=text, channel="api", lang="en")
    return graph.invoke(state, config={"configurable": {"thread_id": state["case_id"]}})


def test_scam_message_is_high_risk(scam_text: str) -> None:
    final = _run(scam_text)
    assert final["status"] == "done"
    assert final["risk_level"] == "high_risk"
    assert final["evidence"], "expected evidence from doc_red_flags"
    assert final["tool_calls"], "expected an audit record"
    assert "HIGH RISK" in final["report_text"]
    # entities were extracted on the way through
    assert "amzon.hr007@gmail.com" in final["entities"]["emails"]


def test_genuine_message_has_no_red_flags(genuine_text: str) -> None:
    final = _run(genuine_text)
    assert final["status"] == "done"
    assert final["risk_level"] == "no_red_flags_found"
    text = final["report_text"].lower()
    assert "verify directly" in text
    assert "1930" in text


def test_audit_does_not_store_raw_text(scam_text: str) -> None:
    final = _run(scam_text)
    for call in final["tool_calls"]:
        assert "amzon.hr007@gmail.com" not in str(call["args"])
