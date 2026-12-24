"""SQLAlchemy models: ``cases`` + ``audit_log``. (Milestone 2)

TODO(ansh/M2):
  cases(id, channel, lang, created_at, status, risk_level, report_json,
        retention_expires_at)
  audit_log(id, case_id, node, event, payload_redacted_json, ts)
Store only REDACTED payloads in audit_log (run through kavach.ingest.pii.redact).
Set retention_expires_at = created_at + settings.retention_days; a cleanup job
deletes expired cases + any raw media.
"""

from __future__ import annotations
