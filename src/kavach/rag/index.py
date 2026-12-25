"""Build / query the ChromaDB scam-pattern index.

Uses ChromaDB's built-in MiniLM (ONNX) embeddings — local, free, no torch and no
API key. The index is seeded from ``seed/scam_patterns.jsonl`` (known scam scripts
+ official advisories, each with a ``source`` for citation).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from kavach.config import get_settings

_COLLECTION = "scam_patterns"
_SEED = Path(__file__).parent / "seed" / "scam_patterns.jsonl"

# Cosine similarity (1 - distance) a hit must clear to count as "similar".
# Tuned on the eval set: at 0.45 genuine job messages matched scam scripts on loose
# topical overlap; 0.6 keeps near-duplicate scam matches while dropping those.
SIMILARITY_THRESHOLD = 0.6


def _client() -> Any:
    import chromadb

    return chromadb.PersistentClient(path=get_settings().chroma_path)


def _collection(create: bool) -> Any:
    client = _client()
    if create:
        return client.get_or_create_collection(_COLLECTION, metadata={"hnsw:space": "cosine"})
    return client.get_collection(_COLLECTION)  # raises if it doesn't exist


def load_seed() -> list[dict[str, Any]]:
    if not _SEED.exists():
        return []
    docs: list[dict[str, Any]] = []
    for line in _SEED.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            docs.append(json.loads(line))
    return docs


def build_index() -> int:
    """(Re)build the collection from the seed corpus. Returns the doc count."""
    docs = load_seed()
    col = _collection(create=True)
    if docs:
        col.upsert(
            ids=[d["id"] for d in docs],
            documents=[d["text"] for d in docs],
            metadatas=[
                {"source": d.get("source", ""), "type": d.get("type", "scam_script")} for d in docs
            ],
        )
    return len(docs)


def retrieve(text: str, k: int = 4) -> list[dict[str, Any]]:
    """Return up to ``k`` seed docs with cosine similarity >= threshold.

    Raises if the collection hasn't been built yet (caller treats that as 'skipped').
    """
    col = _collection(create=False)
    res = col.query(query_texts=[text], n_results=k)
    docs = (res.get("documents") or [[]])[0]
    metas = (res.get("metadatas") or [[]])[0]
    dists = (res.get("distances") or [[]])[0]

    hits: list[dict[str, Any]] = []
    for doc, meta, dist in zip(docs, metas, dists, strict=False):
        similarity = 1.0 - float(dist)
        if similarity >= SIMILARITY_THRESHOLD:
            meta = meta or {}
            hits.append(
                {
                    "excerpt": doc,
                    "source": meta.get("source"),
                    "type": meta.get("type", "scam_script"),
                    "similarity": round(similarity, 3),
                }
            )
    return hits
