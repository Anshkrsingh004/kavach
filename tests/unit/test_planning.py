from __future__ import annotations

from kavach.agent.planning import action_key, applicable_actions, remaining_actions


def test_applicable_actions_derived_from_entities() -> None:
    # Checks are built from entities, filtered to registered tools (no company_name
    # here, and scam_pattern_rag isn't registered until M2c).
    state = {
        "extracted_text": "hello pay deposit",
        "lang": "en",
        "entities": {"domains": ["acme.in"], "links": ["http://x.in"]},
    }
    actions = applicable_actions(state)
    tools = {a["tool"] for a in actions}
    assert tools == {"doc_red_flags", "scam_pattern_rag", "domain_check", "link_analyzer"}
    # one domain_check per domain, one link_analyzer per link
    assert {a["tool"]: a["args"]["domain"] for a in actions if a["tool"] == "domain_check"} == {
        "domain_check": "acme.in"
    }


def test_action_key_is_pii_free_and_stable() -> None:
    assert action_key({"tool": "doc_red_flags", "args": {"text": "secret 9876543210"}}) == (
        "doc_red_flags"
    )
    assert action_key({"tool": "domain_check", "args": {"domain": "acme.in"}}) == (
        "domain_check:acme.in"
    )


def test_remaining_excludes_already_run() -> None:
    state = {
        "extracted_text": "pay deposit",
        "entities": {},
        "tool_calls": [
            {"tool": "doc_red_flags", "args": {"key": "doc_red_flags"}},
            {"tool": "scam_pattern_rag", "args": {"key": "scam_pattern_rag"}},
        ],
    }
    assert remaining_actions(state) == []


def test_no_text_no_actions() -> None:
    assert applicable_actions({"extracted_text": "   ", "entities": {}}) == []
