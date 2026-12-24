"""Metrics over eval runs. (Milestone 4)

TODO(ansh/M4): compute from (label, predicted_risk, latency_ms, tokens):
  * scam catch rate  = recall on the scam class
  * false-alarm rate = genuine messages predicted as flagged
  * latency p50 / p95
  * tokens & est. cost per investigation (₹0, but track usage)
Map risk_level -> flagged: {high_risk, some_red_flags} = flagged;
no_red_flags_found = not flagged; handle 'undetermined' explicitly (report it,
don't silently fold it either way). Only measured numbers; never fabricate.
"""

from __future__ import annotations


def compute_metrics(rows: list[dict]) -> dict:
    raise NotImplementedError("metrics — implement in Milestone 4")
