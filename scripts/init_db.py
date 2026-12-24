"""Create Postgres tables + checkpointer schema. (Milestone 2)

    uv run python scripts/init_db.py

TODO(ansh/M2): create the ``cases`` / ``audit_log`` tables and run the
AsyncPostgresSaver setup() to create its checkpoint tables. Needs the `api` extra
and a running Postgres (``docker compose up -d db``).
"""

from __future__ import annotations


def main() -> None:
    raise NotImplementedError("init_db — implement in Milestone 2")


if __name__ == "__main__":
    main()
