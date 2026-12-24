from __future__ import annotations

from kavach.ingest.pii import redact


def test_redacts_phone_email_aadhaar() -> None:
    text = "Call 9876543210, email amzon.hr007@gmail.com, Aadhaar 1234 5678 9012"
    out = redact(text)
    assert "9876543210" not in out
    assert "amzon.hr007@gmail.com" not in out
    assert "1234 5678 9012" not in out
    # the email DOMAIN is intentionally preserved for downstream analysis
    assert "gmail.com" in out
    assert "[aadhaar-redacted]" in out


def test_redact_is_idempotent_on_clean_text() -> None:
    assert redact("nothing sensitive here") == "nothing sensitive here"
    assert redact("") == ""
