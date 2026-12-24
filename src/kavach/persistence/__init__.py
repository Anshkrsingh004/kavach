"""Postgres persistence (Milestone 2): SQLAlchemy models for ``cases`` and
``audit_log``, plus the AsyncPostgresSaver checkpointer wiring. PII is masked
(``kavach.ingest.pii``) before anything is written to the audit trail."""
