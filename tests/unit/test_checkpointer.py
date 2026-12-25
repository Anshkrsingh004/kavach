from __future__ import annotations

import pytest

from kavach.config import get_settings
from kavach.persistence.checkpointer import _psycopg_conn_string, checkpointer_context


def test_conn_string_strips_sqlalchemy_driver() -> None:
    assert (
        _psycopg_conn_string("postgresql+psycopg://u:p@h:5432/db") == "postgresql://u:p@h:5432/db"
    )


def test_non_postgres_yields_in_memory_saver(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("KAVACH_DATABASE_URL", "sqlite:///x.db")
    get_settings.cache_clear()
    with checkpointer_context() as cp:
        assert cp is not None
        assert type(cp).__name__ in {"InMemorySaver", "MemorySaver"}
