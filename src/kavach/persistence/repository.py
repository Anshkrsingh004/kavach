"""Case CRUD + audit logging. (Milestone 2)

TODO(ansh/M2): ``create_case``, ``get_case``, ``save_report``, ``append_audit``,
``purge_expired``. All writes to audit go through ``kavach.ingest.pii.redact``.
"""

from __future__ import annotations
