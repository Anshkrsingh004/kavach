"""Pydantic schemas for the LLM structured-output calls in the agent.

Kept tiny and bounded on purpose: the planner only *picks an index* among
candidate checks we built ourselves from the entities — it never gets to invent
a tool name or arguments, which is a key prompt-injection defense.
"""

from __future__ import annotations

from pydantic import BaseModel, Field


class PlanDecision(BaseModel):
    """Planner output: which remaining check to run next."""

    next_index: int = Field(
        description="0-based index of the next check to run from the numbered list, "
        "or -1 to finish because there is already enough evidence.",
    )
    reason: str = Field(default="", description="One short sentence explaining the choice.")


class ExtractedFields(BaseModel):
    """Fuzzy entities the regex pass can't reliably get."""

    company_name: str | None = Field(default=None, description="Hiring company, if named.")
    job_title: str | None = Field(default=None, description="Role/title offered, if named.")
