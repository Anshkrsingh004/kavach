"""Single-prompt LLM baseline to compare the agent against. (Milestone 4)

TODO(ansh/M4): one LLM call that takes the raw message and returns a risk_level
using the same enum (no "safe"). This is the "is the agent actually better than
just asking a model?" control. Keep the prompt fixed and versioned.
"""

from __future__ import annotations


def classify_baseline(text: str) -> str:
    raise NotImplementedError("baseline classifier — implement in Milestone 4")
