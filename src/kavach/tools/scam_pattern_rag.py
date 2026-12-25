"""scam_pattern_rag — retrieve similar known scams + official advisories.

Deterministic given a fixed index. If the index isn't built or RAG is disabled,
returns ``skipped`` (a deliberate non-run, not a failure). Retrieval is isolated
in ``kavach.rag.index`` so the tool's evidence logic is easy to test with a fake.
"""

from __future__ import annotations

from typing import Any

from kavach.config import get_settings
from kavach.tools.base import ToolResult, kavach_tool
from kavach.types import Evidence, make_evidence


@kavach_tool("scam_pattern_rag")
def scam_pattern_rag(
    *, text: str, entities: dict[str, Any] | None = None, k: int = 4
) -> ToolResult:
    if not get_settings().enable_rag:
        return ToolResult(tool="scam_pattern_rag", status="skipped", error="rag disabled")

    try:
        from kavach.rag.index import retrieve

        hits = retrieve(text, k=k)
    except Exception as exc:  # index not built yet / chromadb missing
        return ToolResult(
            tool="scam_pattern_rag", status="skipped", error=f"index unavailable: {exc!r}"
        )

    # Hits come back nearest-first. Keep only the single best scam match and the
    # best advisory, so the report shows one clear line of each rather than a
    # repetitive list of near-duplicates.
    evidence: list[Evidence] = []
    seen: set[str] = set()
    for hit in hits:
        is_advisory = hit.get("type") == "advisory"
        kind = "advisory" if is_advisory else "scam"
        if kind in seen:
            continue
        seen.add(kind)
        excerpt = str(hit.get("excerpt", ""))[:160]
        evidence.append(
            make_evidence(
                tool="scam_pattern_rag",
                signal="relevant_advisory" if is_advisory else "similar_known_scam",
                value={"similarity": hit.get("similarity"), "excerpt": excerpt},
                severity="info" if is_advisory else "medium",
                summary=(
                    f"Matches official guidance: {excerpt}"
                    if is_advisory
                    else f"Resembles a known scam pattern (similarity {hit.get('similarity')})."
                ),
                source=hit.get("source"),
            )
        )

    return ToolResult(
        tool="scam_pattern_rag", status="ok", evidence=evidence, raw={"n_hits": len(hits)}
    )
