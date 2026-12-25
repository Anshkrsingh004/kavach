# Kavach — AI Scam Investigator

Kavach investigates suspicious **job / internship offers** (text, link, screenshot,
or offer-letter PDF) like a fraud analyst and returns a **risk level with evidence,
sources, and next steps** — in English or Hindi. It's a LangGraph agent that extracts
entities, decides which checks to run, gathers evidence with tools, and judges the
result under strict safety guardrails.

> **Safety stance:** Kavach never calls a message "safe". It reports *red flags found*
> or *no red flags found — verify directly with the company*. Absence of evidence is
> never a clean bill of health.

Built to run at **₹0** — free tiers and local tooling only, no paid services, no card.

## Status

**Milestones 1–3 complete.** The full agent loop, all five tools, OCR, EN/HI reports,
persistence, the FastAPI gateway, and the Telegram bot are built and green. Investigations
run end-to-end in <5s with no paid services. **Milestone 4** (evaluation harness vs a
single-prompt baseline) is next. See [`docs/PLAN.md`](docs/PLAN.md).

## Quickstart

Requires **Python 3.12** and [**uv**](https://docs.astral.sh/uv/).

```bash
uv sync --group dev                 # create venv, install core + dev deps
uv run pytest                       # run the test suite (no network / no LLM)

# Investigate a message from the CLI (M1: zero API keys needed):
uv run python scripts/run_once.py --text \
  "You are selected! Pay Rs 1999 refundable security deposit to confirm your WFH job. hr.acme@gmail.com"
```

To use real LLMs (opt-in — see note below), copy `.env.example` to `.env`, add a free
[Google AI Studio](https://aistudio.google.com/apikey) key, and install the extra:

```bash
uv sync --group dev --extra llm
```

> **LLM is opt-in.** The deterministic rules + tools are the default workhorse (fast, ₹0).
> Set `KAVACH_USE_LLM_EXTRACT=true` / `KAVACH_USE_LLM_PLANNER=true` for LLM-assisted entity
> extraction / tool selection (slower, since Gemini 3.x "thinking" adds latency).

## Running the API & Telegram bot

```bash
# 1. Postgres + the API, in Docker:
docker compose up -d db && uv sync --extra api
cp .env.example .env            # add KAVACH_TELEGRAM_BOT_TOKEN (from @BotFather) etc.
uv run python scripts/init_db.py
uv run python scripts/seed_rag.py        # needs --extra rag; builds the scam-pattern index

# 2. Serve the gateway:
uv run uvicorn kavach.api.main:create_app --factory --port 8000

# 3. Try the API:
curl -XPOST localhost:8000/investigate -H 'content-type: application/json' \
  -d '{"text":"Pay Rs 2000 security deposit for your WFH job"}'   # -> {case_id, status}
curl localhost:8000/cases/<case_id>                               # -> verdict + report

# 4. Telegram: expose the webhook with a free tunnel and register it:
#    cloudflared tunnel --url http://localhost:8000
#    then set the webhook (uses KAVACH_TELEGRAM_WEBHOOK_SECRET):
#    curl "https://api.telegram.org/bot<token>/setWebhook?url=https://<tunnel>/telegram/webhook&secret_token=<secret>"
```

Everything also runs in one shot with `docker compose up --build` (API on :8000).

## Architecture (v1)

```
message ─► ingest ─► extract ─► plan ⇄ act ─► judge ─► safety ─► report ─► deliver + save
                      (entities)  (tools, budgeted)   (verdict)  (guardrail)   (EN/HI)
```

- **Agent:** LangGraph `StateGraph`, durable via a sync Postgres checkpointer.
- **LLM:** model-agnostic via `init_chat_model` — Gemini default, Groq/Ollama fallback.
- **Tools:** `domain_check`, `link_analyzer`, `company_verifier`, `doc_red_flags`,
  `scam_pattern_rag` — each returns a `ToolResult`, never raises, and runs behind an
  allowlist.
- **Interface:** Telegram bot over a FastAPI webhook; investigations run as async
  background tasks (Redis queue + React web app are v1.1).
- **Storage:** Postgres (cases, audit log, checkpoints) + embedded ChromaDB (RAG).

## Evaluation (measured, not invented)

`eval/` runs the agent **and** a single-prompt LLM baseline over a labeled dataset and
reports only measured numbers. Latest run — n=50 (26 scam / 24 genuine), see
[`eval/results/latest.md`](eval/results/latest.md):

| metric | agent | single-prompt baseline |
| --- | --- | --- |
| scam catch rate (↑) | **100%** | 100% |
| false-alarm rate (↓) | 16.7% | 16.7% |
| latency p50 | **216 ms** | ~6.5 s |
| cost | **₹0 (no LLM calls)** | 1 LLM call / message |

The deterministic agent **matches** a single LLM prompt's accuracy on this set while being
~30× faster, free, and explainable (cited evidence + sources) under safety guardrails. The
remaining false alarms are legitimate onboarding that asks for bank/PAN (cautioned by design)
and loose RAG topical matches. Reproduce:

```bash
uv run python -m eval.harness --no-baseline     # agent only — offline, ₹0
uv run python -m eval.harness                    # + single-prompt baseline (needs an LLM key)
```

## Project layout

```
src/kavach/   agent (state, graph, nodes) · tools · ingest · ocr · rag · report ·
              persistence · api · bot · config · llm · types
eval/         labeled dataset + harness + baseline + metrics (M4)
tests/        unit + integration (fake models, no real LLM)
scripts/      run_once · init_db · seed_rag
```

## Optional extras / local setup

- **OCR:** needs the system `tesseract` binary for screenshots (PDFs use `pypdf`, no binary;
  images can also use the opt-in Gemini-vision fallback). Windows:
  [UB-Mannheim installer](https://github.com/UB-Mannheim/tesseract/wiki) or
  `choco install tesseract`; then `uv sync --extra ocr`.
- **Postgres:** `docker compose up -d db`, then `uv sync --extra api`.
- **RAG:** `uv sync --extra rag` — ChromaDB + a local ONNX MiniLM embedder (no torch, no key);
  then `uv run python scripts/seed_rag.py` to build the index.

## Privacy & retention

Forwarded messages are untrusted and may contain personal data.

- **Redaction:** phone numbers, emails, and Aadhaar-like IDs are masked (`kavach.ingest.pii`)
  before anything is logged or written to `audit_log` — including values that leaked into
  evidence. The audit trail stores PII-free action keys, not raw arguments.
- **Retention:** each case has `retention_expires_at` (= created + `KAVACH_RETENTION_DAYS`,
  default 7); `repository.purge_expired` deletes expired cases and their audit rows.
- **Media:** forwarded screenshots/PDFs go to a temp path and are deleted right after OCR.
- **Secrets:** `.env` is git-ignored; provider keys are read from the environment, never committed.

## How it stays ₹0

- No paid services, nothing needing a card. LLMs are opt-in and free-tier (Gemini / Groq) or
  local (Ollama) via `init_chat_model`, with retry + provider fallback + response caching.
- The **default pipeline is deterministic** (rules + tools + local ONNX RAG embeddings) and
  makes **no LLM calls** — fast and free.
- Free-tier resilience: 429 backoff, provider fallback, per-investigation step/token budgets,
  and tools that fail soft (absence of evidence ⇒ "undetermined", never "safe").
- CI runs on free GitHub Actions minutes with fake models — no real LLM, network, or DB.
