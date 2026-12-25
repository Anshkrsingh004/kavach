"""Metrics over eval runs. Pure functions — only measured numbers, never invented.

A result row is a dict with at least: ``label`` ("scam"|"genuine"), a prediction
key (``agent_pred`` / ``baseline_pred``, a ``RiskLevel``), and a latency key.

Binary mapping for catch/false-alarm: {high_risk, some_red_flags} = "flagged"
(predicts scam); no_red_flags_found / undetermined = not flagged. 'undetermined'
is also reported on its own so a reader can see where the agent abstained.
"""

from __future__ import annotations

from typing import Any

FLAGGED = {"high_risk", "some_red_flags"}


def _percentile(values: list[float], p: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    k = (len(ordered) - 1) * p
    lo = int(k)
    hi = min(lo + 1, len(ordered) - 1)
    return ordered[lo] + (ordered[hi] - ordered[lo]) * (k - lo)


def method_metrics(rows: list[dict[str, Any]], pred_key: str, latency_key: str) -> dict[str, Any]:
    scams = [r for r in rows if r.get("label") == "scam"]
    genuine = [r for r in rows if r.get("label") == "genuine"]

    def is_flagged(r: dict[str, Any]) -> bool:
        return r.get(pred_key) in FLAGGED

    caught = sum(1 for r in scams if is_flagged(r))
    false_alarms = sum(1 for r in genuine if is_flagged(r))
    undetermined = sum(1 for r in rows if r.get(pred_key) == "undetermined")
    latencies = [float(r[latency_key]) for r in rows if r.get(latency_key) is not None]

    return {
        "n": len(rows),
        "n_scam": len(scams),
        "n_genuine": len(genuine),
        "scam_catch_rate": (caught / len(scams)) if scams else None,
        "false_alarm_rate": (false_alarms / len(genuine)) if genuine else None,
        "undetermined": undetermined,
        "latency_ms_p50": round(_percentile(latencies, 0.5)) if latencies else None,
        "latency_ms_p95": round(_percentile(latencies, 0.95)) if latencies else None,
    }


def compute_metrics(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Per-method metrics. Includes ``baseline`` only if any row has a baseline pred."""
    out: dict[str, Any] = {"agent": method_metrics(rows, "agent_pred", "agent_latency_ms")}
    # Only count baseline rows whose call actually produced a prediction (failed/
    # rate-limited calls are excluded so they don't skew the baseline's numbers).
    baseline_rows = [r for r in rows if r.get("baseline_pred") is not None]
    if baseline_rows:
        out["baseline"] = method_metrics(baseline_rows, "baseline_pred", "baseline_latency_ms")
        out["baseline"]["n_evaluated"] = len(baseline_rows)
    return out
