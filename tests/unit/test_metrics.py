from __future__ import annotations

from eval.metrics import compute_metrics, method_metrics


def _rows() -> list[dict]:
    return [
        # 4 scams: 3 flagged (caught), 1 missed (undetermined)
        {"label": "scam", "agent_pred": "high_risk", "agent_latency_ms": 10},
        {"label": "scam", "agent_pred": "some_red_flags", "agent_latency_ms": 20},
        {"label": "scam", "agent_pred": "high_risk", "agent_latency_ms": 30},
        {"label": "scam", "agent_pred": "undetermined", "agent_latency_ms": 40},
        # 2 genuine: 1 false alarm, 1 clean
        {"label": "genuine", "agent_pred": "some_red_flags", "agent_latency_ms": 50},
        {"label": "genuine", "agent_pred": "no_red_flags_found", "agent_latency_ms": 60},
    ]


def test_catch_and_false_alarm_rates() -> None:
    m = method_metrics(_rows(), "agent_pred", "agent_latency_ms")
    assert m["n_scam"] == 4
    assert m["scam_catch_rate"] == 0.75  # 3 of 4
    assert m["false_alarm_rate"] == 0.5  # 1 of 2
    assert m["undetermined"] == 1


def test_latency_percentiles() -> None:
    m = method_metrics(_rows(), "agent_pred", "agent_latency_ms")
    assert m["latency_ms_p50"] is not None
    assert m["latency_ms_p95"] >= m["latency_ms_p50"]


def test_baseline_absent_unless_present() -> None:
    assert "baseline" not in compute_metrics(_rows())
    rows = _rows()
    rows[0]["baseline_pred"] = "high_risk"
    assert "baseline" in compute_metrics(rows)


def test_empty_rows_are_safe() -> None:
    m = method_metrics([], "agent_pred", "agent_latency_ms")
    assert m["scam_catch_rate"] is None
    assert m["latency_ms_p50"] is None
