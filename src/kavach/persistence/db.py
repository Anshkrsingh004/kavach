"""Async engine / session + AsyncPostgresSaver checkpointer. (Milestone 2)

TODO(ansh/M2): build an async SQLAlchemy engine from ``settings.database_url``
(psycopg driver) and expose ``get_checkpointer()`` returning a configured
``AsyncPostgresSaver`` (``langgraph-checkpoint-postgres``) so graph runs are
durable and resumable by ``thread_id`` (= case_id). Needs the `api` extra.
"""

from __future__ import annotations


def get_checkpointer() -> object:
    raise NotImplementedError("AsyncPostgresSaver — implement in Milestone 2")
