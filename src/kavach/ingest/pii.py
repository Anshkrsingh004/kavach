"""PII redaction for logs and the audit trail.

The forwarded message and the people in it are *not* ours to store in the clear.
Before anything is logged or written to the audit table, run it through
:func:`redact` so phone numbers, emails, and Aadhaar-like IDs are masked. The
agent's working state may hold raw values (it needs them to investigate), but
persisted/observable surfaces must be masked.
"""

from __future__ import annotations

import re

_EMAIL_RE = re.compile(r"\b([A-Za-z0-9._%+\-])[A-Za-z0-9._%+\-]*(@[A-Za-z0-9.\-]+\.[A-Za-z]{2,})\b")
_PHONE_RE = re.compile(r"(?<!\d)(?:\+?91[\-\s]?|0)?[6-9]\d{4}[\-\s]?\d{5}(?!\d)")
_AADHAAR_RE = re.compile(r"(?<!\d)\d{4}[\-\s]?\d{4}[\-\s]?\d{4}(?!\d)")


def mask_email(value: str) -> str:
    """``recruiter@acme.in`` -> ``r***@acme.in`` (keeps the domain for analysis)."""
    return _EMAIL_RE.sub(lambda m: f"{m.group(1)}***{m.group(2)}", value)


def mask_phone(value: str) -> str:
    """Mask all but the last 2 digits of Indian mobile numbers."""

    def _m(m: re.Match[str]) -> str:
        digits = re.sub(r"\D", "", m.group(0))
        return f"[phone ***{digits[-2:]}]" if len(digits) >= 2 else "[phone]"

    return _PHONE_RE.sub(_m, value)


def mask_aadhaar(value: str) -> str:
    """Mask 12-digit Aadhaar-like numbers entirely."""
    return _AADHAAR_RE.sub("[aadhaar-redacted]", value)


def redact(text: str) -> str:
    """Apply all redactions. Order matters: Aadhaar before phone so a 12-digit
    ID isn't partially eaten by the phone pattern."""
    if not text:
        return text
    text = mask_aadhaar(text)
    text = mask_email(text)
    text = mask_phone(text)
    return text
