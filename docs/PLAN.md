# Kavach — v1 Plan

> **Status: v1 complete (Milestones 1–4).** Full agent loop, 5 tools, OCR, EN/HI reports,
> FastAPI + Telegram, Postgres persistence + checkpointer, and a measured eval vs a
> single-prompt baseline (`eval/results/latest.md`). 76 tests, ruff/mypy clean, CI green.
> Deferred to **v1.1:** Redis job queue, React web app, grow eval toward 200.

AI scam-investigator agent for **fake job/internship offers**. Forward a message
(text, link, screenshot, or offer-letter PDF) and a LangGraph agent investigates it
like a fraud analyst: extracts entities, decides which checks to run, gathers evidence
with tools, and returns a **risk level + evidence + sources + next steps** in EN/HI.
Production-quality, built from scratch, runs at **₹0**.

## v1 scope
Agent core + **Telegram** (via a FastAPI webhook) + Postgres (checkpointer + cases/audit)
+ embedded ChromaDB + pytest-with-fakes + GitHub Actions CI + docker-compose.
Investigations run as **async background tasks** (no Redis yet). **v1.1 (weeks 5–6):**
Redis job queue + worker, React web app on Vercel, grow eval to ~200. v2: investment-tip
scams.

## Fixed decisions
- Python 3.12, uv, ruff, mypy, pytest. LangChain/LangGraph **1.x** only.
- LLM: Gemini default via `init_chat_model`; Groq/Ollama fallback; response cache; 429 backoff.
- OCR: Tesseract first, Gemini-vision fallback on low confidence.
- Embeddings: local `sentence-transformers` (offline, ₹0).
- Durability: synchronous graph run as a background task, made resumable by
  `AsyncPostgresSaver` (thread_id = case_id).
- Observability: LangSmith free tier, local OpenTelemetry fallback.

## Agent flow
`ingest → extract → plan ⇄ act → judge → safety → report → deliver + save`

## State (contract)
`InvestigationState` (`agent/state.py`): inputs (case_id, channel, lang, raw_input),
ingest (`extracted_text`, `ocr_meta`), `entities`, loop (`next_action`, `step_count`,
`tokens_used`, `budget_exceeded`, additive `tool_calls` + `evidence`), decision
(`risk_level`, `risk_rationale`, `confidence`), safety (`safety_notes`,
`injection_detected`), output (`report`, `report_text`), control (`error`, `status`).
Shared shapes live in `kavach/types.py`.

## Tools (`tools/`, allowlist in `registry.py`)
Each returns a `ToolResult` and never raises (`@kavach_tool` adds timeout + retry +
latency + error normalization).

| Tool | Does | Key evidence | Failure |
|---|---|---|---|
| `domain_check` | WHOIS age, DNS MX/SPF, look-alike vs brands | `domain_age_days`, `lookalike_match`, `no_mx` | WHOIS often blocked → DNS + look-alike partial; cache |
| `link_analyzer` | URL rules + optional threat feed | `in_threat_feed`, `no_https`, `suspicious_tld` | never render page; SSRF guard; rules-only fallback |
| `company_verifier` | keyless web search for company/role | `sender_domain_mismatch`, `no_web_presence` | flakiest — absence ⇒ *undetermined*, never *safe* |
| `doc_red_flags` | EN/HI rule scan for scam tells | upfront fee, sensitive-data ask, no-interview | pure-Python, always succeeds |
| `scam_pattern_rag` | retrieve similar scams + advisories | `similar_known_scam`, `relevant_advisory` | empty index ⇒ skipped |

## Guardrails & safety (non-negotiable)
`MAX_STEPS` + `TOKEN_BUDGET`; tool allowlist; planner tool choice is an enum (injection
can't invent a tool); message content is **data, never instructions**; **no "safe"
verdict**; PII redaction + retention; per-tool timeouts + soft failure.

## Key risks → mitigation
Free-tier 429 → backoff + fallback + cache. Scraping breaks → pin + non-fatal + treat as
undetermined. WHOIS gaps → DNS/look-alike fallback. OCR quality → preprocess + vision
fallback. False positives → severity-weighted scoring; false-alarm rate is an acceptance
gate. Injection → data/instruction split + enum + allowlist. PII → redaction + retention.

## Milestones (each ends green in CI and demoable)
1. **Foundation / walking skeleton** — scaffold, llm layer, `ingest→extract→report`,
   entity extraction, `doc_red_flags`. *Accept:* `uv run pytest` green; `run_once` prints
   a report with entities + red flags, no real LLM.
2. **Tools, plan↔act loop, guardrails, RAG** — controller loop (budgets, allowlist), four
   tools, OCR, judge + safety, Postgres checkpointer, cases/audit + redaction, Chroma seed.
   *Accept:* loop picks tools by evidence; durable/resumable; per-tool + integration +
   safety tests pass.
3. **Interfaces, bilingual, privacy** — FastAPI (`/investigate` background task,
   `/cases/{id}`, `/telegram/webhook`, `/health`) + auth + rate limit; Telegram bot; EN/HI
   render + 1930/cybercrime footer; retention cleanup; docker-compose up. *Accept:* forward
   a scam screenshot → report in chosen language; route tests pass.
4. **Evaluation, hardening, polish** — ~50 labeled messages, single-prompt baseline,
   harness + metrics (catch rate, false-alarm, latency p50/p95, token/cost), agent-vs-
   baseline report (n/date/model/commit); SSRF + injection hardening; README + traces.
   *Accept:* real metrics table over ≥50 items vs baseline; CI green; reproducible.

## Verify end-to-end
`uv run pytest` · `uv run python scripts/run_once.py --text "…"` · (M2+)
`docker compose up -d db` → `init_db` → `seed_rag` · (M3) Telegram via cloudflared/ngrok ·
(M4) `uv run python -m eval.harness --dataset eval/dataset/…`.
