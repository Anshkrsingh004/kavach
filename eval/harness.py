"""Run the agent + baseline over a labeled dataset. (Milestone 4)

    uv run python -m eval.harness --dataset eval/dataset/v0.jsonl

TODO(ansh/M4): load the jsonl, run each item through the agent and the baseline,
collect (label, predicted, latency, tokens), hand to ``metrics.compute_metrics``,
and print a table tagged with n / date / model / git commit. Use the LLM cache so
repeated runs are cheap. Only measured numbers.

Dataset row schema (eval/dataset/*.jsonl):
  {"id","channel","lang","input":{"text"|"url"|...},"label":"scam"|"genuine",
   "scam_type","notes"}
"""

from __future__ import annotations


def main() -> None:
    raise NotImplementedError("eval harness — implement in Milestone 4")


if __name__ == "__main__":
    main()
