"""Build the ChromaDB scam-pattern index from the seed corpus.

    uv run python scripts/seed_rag.py

Needs the `rag` extra:  uv sync --group dev --extra rag
First run downloads a small MiniLM ONNX model (~80 MB), then it's cached.
"""

from __future__ import annotations


def main() -> None:
    from kavach.rag.index import build_index

    count = build_index()
    print(f"Indexed {count} scam-pattern documents into ChromaDB.")


if __name__ == "__main__":
    main()
