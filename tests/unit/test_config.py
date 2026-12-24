from __future__ import annotations

from kavach.config import Settings, get_settings


def test_defaults_are_sane() -> None:
    s = Settings()
    assert s.llm_provider in {"google_genai", "groq", "ollama"}
    assert s.max_steps >= 1
    assert s.token_budget > 0
    assert s.redact_pii_in_logs is True


def test_get_settings_is_cached() -> None:
    assert get_settings() is get_settings()
