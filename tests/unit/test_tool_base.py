from __future__ import annotations

import time

from kavach.tools.base import ToolResult, kavach_tool


@kavach_tool("ok_tool")
def _ok_tool() -> ToolResult:
    return ToolResult(tool="ok_tool", status="ok")


@kavach_tool("boom_tool")
def _boom_tool() -> ToolResult:
    raise ValueError("kaboom")


@kavach_tool("slow_tool", timeout_s=0.1)
def _slow_tool() -> ToolResult:
    time.sleep(1.0)
    return ToolResult(tool="slow_tool", status="ok")


def test_ok_tool_passes_through() -> None:
    r = _ok_tool()
    assert r.status == "ok"
    assert r.tool == "ok_tool"
    assert r.latency_ms >= 0


def test_exception_becomes_error_result() -> None:
    r = _boom_tool()
    assert r.status == "error"
    assert r.error is not None and "kaboom" in r.error


def test_timeout_becomes_timeout_result() -> None:
    r = _slow_tool()
    assert r.status == "timeout"
    assert r.error is not None and "timed out" in r.error
