"""Pure helpers for the plan/act loop — no LLM, no I/O, easy to unit-test.

The important idea: **candidate tool calls are derived from the extracted
entities**, not from the message text or the model. Injected instructions in a
scam message therefore cannot create a tool call — the worst they can do is sit
in a field we treat as data. Each candidate is also filtered against the tool
allowlist, so only registered tools can ever run.
"""

from __future__ import annotations

from typing import Any

from kavach.agent.state import InvestigationState
from kavach.tools import available_tools


def applicable_actions(state: InvestigationState) -> list[dict[str, Any]]:
    """Build the list of ``{"tool", "args"}`` checks that make sense for this case,
    given the entities we extracted and the tools currently registered."""
    ents = state.get("entities") or {}
    text = state.get("extracted_text", "") or ""
    lang = state.get("lang", "en")
    allow = set(available_tools())
    actions: list[dict[str, Any]] = []

    def add(tool: str, args: dict[str, Any]) -> None:
        if tool in allow:
            actions.append({"tool": tool, "args": args})

    # Text-wide checks (always applicable when there's any text).
    if text.strip():
        add("doc_red_flags", {"text": text, "lang": lang})
        add("scam_pattern_rag", {"text": text, "entities": ents})

    # Entity-specific checks (one per distinct entity).
    for domain in ents.get("domains", []) or []:
        add("domain_check", {"domain": domain})
    for url in ents.get("links", []) or []:
        add("link_analyzer", {"url": url})
    if ents.get("company_name"):
        domains = ents.get("domains") or []
        add(
            "company_verifier",
            {
                "company": ents["company_name"],
                "domain": domains[0] if domains else None,
                "role": ents.get("job_title"),
            },
        )
    return actions


def action_key(action: dict[str, Any]) -> str:
    """A stable, PII-free identifier for an action, used to dedupe runs and to
    label the audit trail. Deliberately excludes raw message text."""
    tool = action["tool"]
    args = action.get("args", {})
    if tool == "domain_check":
        return f"domain_check:{args.get('domain')}"
    if tool == "link_analyzer":
        return f"link_analyzer:{args.get('url')}"
    if tool == "company_verifier":
        return f"company_verifier:{args.get('company')}"
    # text-wide tools run at most once
    return str(tool)


def done_keys(state: InvestigationState) -> set[str]:
    """Keys of actions already executed (read from the audit trail)."""
    keys: set[str] = set()
    for call in state.get("tool_calls", []) or []:
        key = call.get("args", {}).get("key")
        if key:
            keys.add(key)
    return keys


def remaining_actions(state: InvestigationState) -> list[dict[str, Any]]:
    """Applicable actions that haven't run yet."""
    done = done_keys(state)
    return [a for a in applicable_actions(state) if action_key(a) not in done]
