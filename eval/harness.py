"""Run the agent + a single-prompt baseline over the labeled dataset and report
MEASURED metrics (never invented).

    uv run python -m eval.harness                 # agent + baseline, network tools off
    uv run python -m eval.harness --no-baseline   # agent only (fully offline, ₹0)
    uv run python -m eval.harness --network       # also enable WHOIS/search tools

Writes a markdown report (default eval/results/latest.md) tagged with n / date /
model / git commit / config so every number is reproducible and attributable.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import time
from datetime import date
from pathlib import Path
from typing import Any


def _load(path: str) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def _git_commit() -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "--short", "HEAD"]).decode().strip()
    except Exception:
        return "unknown"


def _fmt_pct(value: float | None) -> str:
    return f"{value * 100:.1f}%" if value is not None else "—"


def _render(metrics: dict[str, Any], meta: dict[str, Any]) -> str:
    lines = [
        "# Kavach evaluation — agent vs single-prompt baseline",
        "",
        f"- date: {meta['date']}  ·  commit: `{meta['commit']}`",
        f"- dataset: `{meta['dataset']}`  ·  n={meta['n']} "
        f"({meta['n_scam']} scam / {meta['n_genuine']} genuine)",
        f"- agent config: network_tools={meta['network']}, llm_assist=off (deterministic)",
        f"- baseline model: {meta['baseline_model']}",
        "",
        "| metric | agent | baseline |",
        "| --- | --- | --- |",
    ]
    agent = metrics["agent"]
    base = metrics.get("baseline")

    def cell(d: dict[str, Any] | None, key: str, pct: bool = False) -> str:
        if d is None:
            return "—"
        val = d.get(key)
        return _fmt_pct(val) if pct else ("—" if val is None else str(val))

    lines += [
        f"| scam catch rate (↑) | {cell(agent, 'scam_catch_rate', True)} | "
        f"{cell(base, 'scam_catch_rate', True)} |",
        f"| false-alarm rate (↓) | {cell(agent, 'false_alarm_rate', True)} | "
        f"{cell(base, 'false_alarm_rate', True)} |",
        f"| undetermined | {cell(agent, 'undetermined')} | {cell(base, 'undetermined')} |",
        f"| latency p50 (ms) | {cell(agent, 'latency_ms_p50')} | {cell(base, 'latency_ms_p50')} |",
        f"| latency p95 (ms) | {cell(agent, 'latency_ms_p95')} | {cell(base, 'latency_ms_p95')} |",
        "",
        "Cost: ₹0 (free tiers / local). The agent's default path makes no LLM calls.",
    ]
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Kavach evaluation harness.")
    parser.add_argument("--dataset", default="eval/dataset/v0.jsonl")
    parser.add_argument("--out", default="eval/results/latest.md")
    parser.add_argument("--network", action="store_true", help="enable WHOIS/search tools")
    parser.add_argument("--no-baseline", action="store_true", help="skip the LLM baseline")
    args = parser.parse_args()

    # Deterministic agent by default: no network tools unless asked.
    if not args.network:
        os.environ["KAVACH_ENABLE_NETWORK_TOOLS"] = "false"

    from kavach.agent import initial_state
    from kavach.config import get_settings
    from kavach.service import investigate

    get_settings.cache_clear()
    settings = get_settings()
    run_baseline = not args.no_baseline
    classify_baseline = None
    if run_baseline:
        from eval.baseline import classify_baseline

    data = _load(args.dataset)
    rows: list[dict[str, Any]] = []
    for item in data:
        text = item.get("input", {}).get("text", "")
        lang = item.get("lang", "en")

        t0 = time.perf_counter()
        final = investigate(initial_state(text=text, lang=lang, channel="api"))
        row: dict[str, Any] = {
            "id": item["id"],
            "label": item["label"],
            "agent_pred": final.get("risk_level"),
            "agent_latency_ms": int((time.perf_counter() - t0) * 1000),
        }
        if run_baseline and classify_baseline is not None:
            t1 = time.perf_counter()
            try:
                row["baseline_pred"] = classify_baseline(text)
            except Exception as exc:  # rate-limited / no key — record as unavailable
                row["baseline_pred"] = None
                print(f"  baseline failed for {item['id']}: {exc!r}")
            row["baseline_latency_ms"] = int((time.perf_counter() - t1) * 1000)
        rows.append(row)
        print(f"{item['id']:>12}  label={item['label']:<8} agent={row['agent_pred']}")

    from eval.metrics import compute_metrics

    metrics = compute_metrics(rows)
    scams = [r for r in data if r["label"] == "scam"]
    meta = {
        "date": date.today().isoformat(),
        "commit": _git_commit(),
        "dataset": args.dataset,
        "n": len(data),
        "n_scam": len(scams),
        "n_genuine": len(data) - len(scams),
        "network": args.network,
        "baseline_model": (
            f"{settings.llm_provider}:{settings.llm_model}" if run_baseline else "—"
        ),
    }
    report = _render(metrics, meta)

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(report + "\n", encoding="utf-8")
    print("\n" + report)
    print(f"\nWrote {out_path}")


if __name__ == "__main__":
    main()
