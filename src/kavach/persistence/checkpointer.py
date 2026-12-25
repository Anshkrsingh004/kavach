"""LangGraph checkpointer selection.

A checkpointer persists the graph's state at each super-step, making a run
durable and resumable by ``thread_id`` (= case_id). We open one per investigation
(fine for free-tier traffic) via a context manager:

  * Postgres URL  -> sync ``PostgresSaver`` (durable; needs the `api` extra + a DB)
  * anything else -> ``InMemorySaver`` (SQLite dev / tests — no durability, no deps)

Sync (not async) because the graph is invoked synchronously inside a background task.
"""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

from kavach.config import get_settings

try:
    from langgraph.checkpoint.memory import InMemorySaver
except ImportError:  # pragma: no cover
    from langgraph.checkpoint.memory import MemorySaver as InMemorySaver


def _psycopg_conn_string(database_url: str) -> str:
    """SQLAlchemy URL (postgresql+psycopg://...) -> psycopg conn string."""
    return database_url.replace("postgresql+psycopg2", "postgresql").replace(
        "postgresql+psycopg", "postgresql"
    )


@contextmanager
def checkpointer_context() -> Iterator[Any]:
    url = get_settings().database_url
    if url.startswith("postgres"):
        from langgraph.checkpoint.postgres import PostgresSaver

        with PostgresSaver.from_conn_string(_psycopg_conn_string(url)) as saver:
            saver.setup()  # idempotent: ensures checkpoint tables exist
            yield saver
    else:
        yield InMemorySaver()
