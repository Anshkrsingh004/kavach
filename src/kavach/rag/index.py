"""Build / load the ChromaDB scam-pattern collection. (Milestone 2)

TODO(ansh/M2): embedded ``chromadb`` persistent client at ``settings.chroma_path``
with a local ``sentence-transformers`` embedding function (offline, ₹0). Seed the
collection from ``kavach/rag/seed/`` (known scam scripts + official advisories,
each with a ``source`` for citation). Expose ``get_collection()`` and
``retrieve(text, k)``. Import heavy libs inside functions (needs the `rag` extra).
"""

from __future__ import annotations


def build_index() -> None:
    raise NotImplementedError("RAG index build — implement in Milestone 2")


def retrieve(text: str, k: int = 4) -> list[dict]:
    raise NotImplementedError("RAG retrieval — implement in Milestone 2")
