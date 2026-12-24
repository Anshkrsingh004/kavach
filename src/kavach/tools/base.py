"""The uniform contract every Kavach tool obeys.

Why a contract: tools reach out to flaky, free-tier, rate-limited services. If a
tool could raise or hang, one bad WHOIS lookup would crash (or stall) an entire
investigation. So every tool is wrapped so that it:

  * **never raises into the graph** — failures become ``ToolResult(status=...)``;
  * has a **hard timeout** (cross-platform, thread-based);
  * reports **latency**; and
  * carries its **name** for the audit trail.

Tools are called with keyword arguments only (``tool(**args)``), which keeps the
planner's ``{"tool": ..., "args": {...}}`` dispatch clean and explicit.
"""

from __future__ import annotations

import functools
import time
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from concurrent.futures import TimeoutError as FutureTimeout
from typing import Any

from pydantic import BaseModel, Field

from kavach.config import get_settings
from kavach.types import Evidence, ToolStatus

# Shared worker pool for tool timeouts. NOTE: a timed-out tool's thread keeps
# running until its own network call returns — we just stop *waiting* on it.
# That's fine for bounded network I/O and avoids unkillable-thread hacks.
_EXECUTOR = ThreadPoolExecutor(max_workers=4, thread_name_prefix="kavach-tool")


class ToolResult(BaseModel):
    """Everything a tool hands back. Evidence is the payload the agent reasons
    over; ``raw`` is kept for the audit log / debugging only."""

    tool: str
    status: ToolStatus = "ok"
    evidence: list[Evidence] = Field(default_factory=list)
    raw: dict[str, Any] = Field(default_factory=dict)
    error: str | None = None
    latency_ms: int = 0
    cached: bool = False


ToolFn = Callable[..., ToolResult]


def kavach_tool(name: str, *, timeout_s: float | None = None) -> Callable[[ToolFn], ToolFn]:
    """Decorate a ``(**kwargs) -> ToolResult`` function with the uniform contract.

    ``timeout_s`` overrides the global ``KAVACH_TOOL_TIMEOUT_S`` for this tool.
    """

    def decorator(fn: ToolFn) -> ToolFn:
        @functools.wraps(fn)
        def wrapper(**kwargs: Any) -> ToolResult:
            limit = timeout_s if timeout_s is not None else get_settings().tool_timeout_s
            start = time.perf_counter()
            try:
                result = _EXECUTOR.submit(fn, **kwargs).result(timeout=limit)
            except FutureTimeout:
                result = ToolResult(
                    tool=name, status="timeout", error=f"timed out after {limit:.0f}s"
                )
            except Exception as exc:
                result = ToolResult(tool=name, status="error", error=repr(exc))
            result.tool = name
            result.latency_ms = int((time.perf_counter() - start) * 1000)
            return result

        wrapper._kavach_tool_name = name  # type: ignore[attr-defined]
        return wrapper

    return decorator
