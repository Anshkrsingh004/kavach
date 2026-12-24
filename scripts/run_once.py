"""Run one Kavach investigation from the command line.

    uv run python scripts/run_once.py --text "You are selected! Pay ₹1500 refundable
    security deposit to confirm your work-from-home job. Contact hr.acme@gmail.com"

M1: uses deterministic checks only, so this works with zero API keys.
"""

from __future__ import annotations

import argparse
import contextlib
import sys
from typing import Literal, cast

from rich.console import Console
from rich.panel import Panel

from kavach.agent import compile_graph, initial_state


def _force_utf8_output() -> None:
    """Reports contain emoji; legacy Windows consoles default to cp1252 and would
    crash on them. Switch stdout/stderr to UTF-8 (no-op where already UTF-8)."""
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is not None:
            with contextlib.suppress(ValueError, OSError):
                reconfigure(encoding="utf-8", errors="replace")


def main() -> None:
    _force_utf8_output()

    parser = argparse.ArgumentParser(description="Run one Kavach investigation.")
    parser.add_argument("--text", help="message text to investigate")
    parser.add_argument("--url", help="a suspicious URL")
    parser.add_argument("--lang", default="en", choices=["en", "hi"])
    args = parser.parse_args()
    if not (args.text or args.url):
        parser.error("provide --text and/or --url")

    console = Console()
    state = initial_state(
        text=args.text,
        url=args.url,
        lang=cast(Literal["en", "hi"], args.lang),
        channel="api",
    )
    graph = compile_graph()
    final = graph.invoke(state, config={"configurable": {"thread_id": state["case_id"]}})

    console.print(
        Panel(
            final.get("report_text", "(no report produced)"),
            title=f"Kavach · case {state['case_id'][:8]} · {final.get('risk_level')}",
            expand=False,
        )
    )


if __name__ == "__main__":
    main()
