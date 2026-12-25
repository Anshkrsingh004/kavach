"""FastAPI gateway tests over a temp SQLite DB (no Postgres, no network, no LLM).

Starlette's TestClient runs background tasks before returning, so a submitted
investigation is already finished by the time we poll.
"""

from __future__ import annotations

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient


def _client(tmp_path: pytest.TempPathFactory, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    db = tmp_path / "api_test.db"  # type: ignore[operator]
    monkeypatch.setenv("KAVACH_DATABASE_URL", f"sqlite:///{db.as_posix()}")
    from kavach.config import get_settings
    from kavach.persistence.db import get_engine

    get_settings.cache_clear()
    get_engine.cache_clear()
    from kavach.api.main import create_app

    return TestClient(create_app())


@pytest.fixture
def client(tmp_path, monkeypatch: pytest.MonkeyPatch) -> Iterator[TestClient]:
    from kavach.persistence.db import get_engine

    with _client(tmp_path, monkeypatch) as c:
        yield c
    get_engine.cache_clear()


def test_health(client: TestClient) -> None:
    assert client.get("/health").json() == {"status": "ok"}


def test_investigate_and_poll(client: TestClient, scam_text: str) -> None:
    resp = client.post("/investigate", json={"text": scam_text})
    assert resp.status_code == 202
    case_id = resp.json()["case_id"]

    poll = client.get(f"/cases/{case_id}")
    assert poll.status_code == 200
    body = poll.json()
    assert body["status"] == "done"
    assert body["risk_level"] == "high_risk"
    assert body["report"]["risk_level"] == "high_risk"


def test_unknown_case_is_404(client: TestClient) -> None:
    assert client.get("/cases/does-not-exist").status_code == 404


def test_investigate_requires_input(client: TestClient) -> None:
    assert client.post("/investigate", json={}).status_code == 422


def test_api_key_enforced(tmp_path, monkeypatch: pytest.MonkeyPatch, scam_text: str) -> None:
    monkeypatch.setenv("KAVACH_API_KEY", "secret123")
    from kavach.persistence.db import get_engine

    with _client(tmp_path, monkeypatch) as c:
        assert c.post("/investigate", json={"text": scam_text}).status_code == 401
        ok = c.post("/investigate", json={"text": scam_text}, headers={"X-API-Key": "secret123"})
        assert ok.status_code == 202
    get_engine.cache_clear()
