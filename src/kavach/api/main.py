"""FastAPI app factory. (Milestone 3)

TODO(ansh/M3): ``create_app()`` mounting routes:
  GET  /health
  POST /investigate     -> create case, kick off agent as a background task, return case_id
  GET  /cases/{id}      -> poll status/result
  POST /telegram/webhook-> verify secret-token header, enqueue background investigation
Add API-key auth (deps.py), Telegram secret-token check, and in-process rate
limiting (rate_limit.py). Needs the `api` extra.
"""

from __future__ import annotations


def create_app() -> object:
    raise NotImplementedError("FastAPI app — implement in Milestone 3")
