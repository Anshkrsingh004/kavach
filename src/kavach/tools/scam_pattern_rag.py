"""scam_pattern_rag — retrieve similar known scams + official advisories.

STATUS: stub (Milestone 2). Not yet in the registry allowlist.

Contract
--------
Input (kwargs):   text: str, entities: dict | None = None, k: int = 4
Returns:          ToolResult with evidence such as:
    similar_known_scam  (medium) value={"score": 0.xx, "excerpt": "..."} source=...
    relevant_advisory   (info)   value="..."  source="cybercrime.gov.in/..."

Failure behavior: if the Chroma index is missing/empty → status="skipped".
Deterministic over a fixed index → testable with a tiny fixture collection.

TODO(ansh): implement with embedded ChromaDB + local sentence-transformers
embeddings (see `kavach.rag.index`). Import those inside the function so the
package imports without the `rag` extra installed.
"""

from __future__ import annotations

from kavach.tools.base import ToolResult, kavach_tool


@kavach_tool("scam_pattern_rag")
def scam_pattern_rag(*, text: str, entities: dict | None = None, k: int = 4) -> ToolResult:
    return ToolResult(tool="scam_pattern_rag", status="skipped", error="not implemented (M2)")
