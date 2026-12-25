"""Create the Kavach database tables.

    uv run python scripts/init_db.py

Creates the ORM tables (cases, audit_log) in the configured database
(KAVACH_DATABASE_URL). For Postgres, first start it: ``docker compose up -d db``,
and install the driver: ``uv sync --extra api``. The LangGraph Postgres
checkpointer's own tables are created by the app at startup (Milestone 3).
"""

from __future__ import annotations


def main() -> None:
    from kavach.persistence.db import get_engine, init_tables

    engine = get_engine()
    init_tables(engine)
    print(f"Created Kavach tables (cases, audit_log) in {engine.url}.")


if __name__ == "__main__":
    main()
