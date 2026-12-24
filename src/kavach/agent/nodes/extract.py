"""extract node — pull structured entities from the text."""

from __future__ import annotations

from typing import Any

from kavach.agent.state import InvestigationState
from kavach.ingest import extract_entities


def extract(state: InvestigationState) -> dict[str, Any]:
    """Populate ``entities``.

    M1: deterministic regex pass only (emails, links, domains, phones, money).
    TODO(ansh/M2): add an LLM structured-output pass for the fuzzy fields
    (``company_name``, ``job_title``) and merge it with the regex entities.
    Remember: the message is untrusted *data* for that LLM call, never instructions.
    """
    text = state.get("extracted_text", "")
    entities = extract_entities(text)
    return {"entities": entities}
