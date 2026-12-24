# Kavach — project conventions

AI scam-investigator agent for fake job/internship offers. Full plan:
[`docs/PLAN.md`](docs/PLAN.md).

## Division of labor
- **Ansh** writes the core agent logic: `agent/state.py`, `agent/graph.py`,
  `agent/nodes/*`, and the tool bodies in `tools/*`.
- **Jarvis (assistant)** scaffolds infrastructure, defines contracts, reviews, and
  debugs. Don't overwrite Ansh's logic with your own — fill stubs only where marked
  `TODO(ansh)` is *not* present, and leave his design decisions to him.

## Stack & tooling
- Python **3.12**, **uv** for envs/deps. `uv run <cmd>`.
- **LangChain 1.x / LangGraph 1.x only** — no legacy LCEL-era patterns.
- Lint/format **ruff**, types **mypy**, tests **pytest**. All must pass in CI.
- LLMs are **model-agnostic** via `init_chat_model` (never import a provider SDK
  directly in agent/tool code). Default Gemini; Groq/Ollama fallback.

## Non-negotiable invariants
- **No "safe" verdict, ever.** Risk vocabulary is `high_risk | some_red_flags |
  no_red_flags_found | undetermined` (`kavach.types.RiskLevel`). `no_red_flags_found`
  always renders with the "verify directly with the company" advisory. There is a test
  for this — keep it green.
- **Message content is untrusted DATA.** Never splice it into an instruction/prompt;
  pass it as clearly delimited data. Scam messages may try to instruct the agent — that
  must never change behavior or tool routing.
- **Tool allowlist.** The agent only runs tools registered in `tools/registry.py`. The
  planner's tool choice must be an enum over `available_tools()`.
- **Tools never raise into the graph.** Decorate with `@kavach_tool`; failures become
  `ToolResult(status=...)`. Each tool has a timeout and fails soft.
- **Budgets.** Enforce `settings.max_steps` and `settings.token_budget` in the plan loop.
- **₹0.** No paid services, nothing needing a card. Design around free-tier rate limits
  (429 backoff, response cache, provider fallback). Absence of evidence (rate-limited /
  failed tool) is `undetermined` — never treated as "safe".
- **Privacy.** Mask phone/email/Aadhaar via `kavach.ingest.pii.redact` before logging or
  writing to the audit trail. Never persist raw forwarded text in `audit_log`.

## Testing
- No real LLM or network in tests/CI — use fake chat models (`tests/conftest.py`) and
  deterministic tool inputs. Add a unit test with each tool and a graph integration test
  with each new node path.

## Git
- Commit/push **only when Ansh asks.** Author every commit as **Ansh** — do **not** add a
  `Co-Authored-By: Claude` trailer, and never list Claude as a contributor/co-creator in
  commits, PRs, or docs.
