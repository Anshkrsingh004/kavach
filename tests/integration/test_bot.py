"""Telegram bot tests: the offline investigate-and-format helper + webhook auth.

The happy webhook path needs a real bot token + Telegram, so it's exercised live
(see README), not here. These cover what's verifiable offline."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient


def _make_client(
    tmp_path,
    monkeypatch: pytest.MonkeyPatch,
    *,
    token: str | None = None,
    secret: str | None = None,
) -> TestClient:
    db = tmp_path / "bot_test.db"
    monkeypatch.setenv("KAVACH_DATABASE_URL", f"sqlite:///{db.as_posix()}")
    if token:
        monkeypatch.setenv("KAVACH_TELEGRAM_BOT_TOKEN", token)
    if secret:
        monkeypatch.setenv("KAVACH_TELEGRAM_WEBHOOK_SECRET", secret)
    from kavach.config import get_settings
    from kavach.persistence.db import get_engine

    get_settings.cache_clear()
    get_engine.cache_clear()
    from kavach.api.main import create_app

    return TestClient(create_app())


def test_build_reply_offline(tmp_path, monkeypatch: pytest.MonkeyPatch, scam_text: str) -> None:
    db = tmp_path / "reply.db"
    monkeypatch.setenv("KAVACH_DATABASE_URL", f"sqlite:///{db.as_posix()}")
    from kavach.config import get_settings
    from kavach.persistence.db import get_engine, init_tables

    get_settings.cache_clear()
    get_engine.cache_clear()
    init_tables(get_engine())

    from kavach.bot.telegram import build_reply

    assert "HIGH RISK" in build_reply(text=scam_text, lang="en")
    assert "अत्यधिक जोखिम" in build_reply(text=scam_text, lang="hi")
    get_engine.cache_clear()


def test_webhook_503_without_token(tmp_path, monkeypatch: pytest.MonkeyPatch) -> None:
    from kavach.persistence.db import get_engine

    with _make_client(tmp_path, monkeypatch) as c:
        assert c.post("/telegram/webhook", json={"update_id": 1}).status_code == 503
    get_engine.cache_clear()


def test_webhook_403_on_bad_secret(tmp_path, monkeypatch: pytest.MonkeyPatch) -> None:
    from kavach.persistence.db import get_engine

    with _make_client(tmp_path, monkeypatch, token="123:abc", secret="s3cret") as c:
        resp = c.post(
            "/telegram/webhook",
            json={"update_id": 1},
            headers={"X-Telegram-Bot-Api-Secret-Token": "wrong"},
        )
        assert resp.status_code == 403
    get_engine.cache_clear()
