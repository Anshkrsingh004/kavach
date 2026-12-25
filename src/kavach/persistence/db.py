"""Engine / session factory + table creation.

Synchronous SQLAlchemy — the graph runs synchronously, and the API (M3) calls
these from background tasks. The LangGraph Postgres *checkpointer* (durable graph
state) is a separate concern wired in M3 where the connection lifecycle lives.
"""

from __future__ import annotations

from functools import lru_cache

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker

from kavach.config import get_settings
from kavach.persistence.models import Base


@lru_cache
def get_engine() -> Engine:
    """App engine from ``settings.database_url`` (Postgres in prod). Tests build
    their own SQLite engine instead of calling this."""
    return create_engine(get_settings().database_url, future=True)


def get_sessionmaker() -> sessionmaker[Session]:
    return sessionmaker(bind=get_engine(), expire_on_commit=False)


def init_tables(engine: Engine | None = None) -> None:
    """Create the ORM tables if they don't exist."""
    Base.metadata.create_all(engine or get_engine())
