from __future__ import annotations

import pytest

from kavach.config import get_settings
from kavach.tools.scam_pattern_rag import scam_pattern_rag


def test_skipped_when_rag_disabled() -> None:
    # autouse fixture disables RAG -> skipped, and must NOT imply legitimacy.
    result = scam_pattern_rag(text="pay a refundable deposit for your WFH job")
    assert result.status == "skipped"
    assert result.evidence == []


def test_builds_evidence_from_hits(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("KAVACH_ENABLE_RAG", "true")
    get_settings.cache_clear()
    fake_hits = [
        {
            "excerpt": "pay a refundable security deposit to join",
            "source": "x",
            "type": "scam_script",
            "similarity": 0.82,
        },
        {
            "excerpt": "never pay fees to get a job",
            "source": "https://cybercrime.gov.in",
            "type": "advisory",
            "similarity": 0.61,
        },
    ]
    monkeypatch.setattr("kavach.rag.index.retrieve", lambda text, k=4: fake_hits)

    result = scam_pattern_rag(text="you are selected, pay deposit")
    assert result.status == "ok"
    assert {e["signal"] for e in result.evidence} == {"similar_known_scam", "relevant_advisory"}


def test_missing_index_is_skipped_not_error(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("KAVACH_ENABLE_RAG", "true")
    get_settings.cache_clear()

    def boom(text: str, k: int = 4) -> list:
        raise RuntimeError("collection scam_patterns does not exist")

    monkeypatch.setattr("kavach.rag.index.retrieve", boom)
    result = scam_pattern_rag(text="hi")
    assert result.status == "skipped"
    assert result.evidence == []
