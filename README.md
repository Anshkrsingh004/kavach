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

**Milestone 1 — walking skeleton** (current). The agent runs `ingest → extract → report`
end-to-end on text and produces a real report using deterministic checks
(`doc_red_flags`), with no LLM or network calls required. Later milestones add the
planning loop, the remaining tools, OCR, the Telegram/FastAPI interface, and a measured
evaluation. See [`docs/PLAN.md`](docs/PLAN.md).

## Quickstart

Requires **Python 3.12** and [**uv**](https://docs.astral.sh/uv/).

```bash
uv sync --group dev                 # create venv, install core + dev deps
uv run pytest                       # run the test suite (no network / no LLM)

# Investigate a message from the CLI (M1: zero API keys needed):
uv run python scripts/run_once.py --text \
  "You are selected! Pay Rs 1999 refundable security deposit to confirm your WFH job. hr.acme@gmail.com"
```

To use real LLMs later, copy `.env.example` to `.env`, add a free
[Google AI Studio](https://aistudio.google.com/apikey) key, and install the extra:

```bash
uv sync --group dev --extra llm
```

## Architecture (v1)

```
message ─► ingest ─► extract ─► plan ⇄ act ─► judge ─► safety ─► report ─► deliver + save
                      (entities)  (tools, budgeted)   (verdict)  (guardrail)   (EN/HI)
```

- **Agent:** LangGraph `StateGraph`, durable via a Postgres checkpointer (M2).
- **LLM:** model-agnostic via `init_chat_model` — Gemini default, Groq/Ollama fallback.
- **Tools:** `domain_check`, `link_analyzer`, `company_verifier`, `doc_red_flags`,
  `scam_pattern_rag` — each returns a `ToolResult`, never raises, and runs behind an
  allowlist.
- **Interface:** Telegram bot over a FastAPI webhook; investigations run as async
  background tasks (Redis queue + React web app are v1.1).
- **Storage:** Postgres (cases, audit log, checkpoints) + embedded ChromaDB (RAG).

## Project layout

```
src/kavach/   agent (state, graph, nodes) · tools · ingest · ocr · rag · report ·
              persistence · api · bot · config · llm · types
eval/         labeled dataset + harness + baseline + metrics (M4)
tests/        unit + integration (fake models, no real LLM)
scripts/      run_once · init_db · seed_rag
```

## Setup notes for later milestones

- **OCR (M2):** needs the system `tesseract` binary.
  Windows: [UB-Mannheim installer](https://github.com/UB-Mannheim/tesseract/wiki) or
  `choco install tesseract`. Then `uv sync --extra ocr`.
- **Postgres (M2):** `docker compose up -d db`.
- **RAG (M2):** `uv sync --extra rag` (pulls `sentence-transformers`).

## Privacy

Forwarded messages are untrusted and may contain personal data. Phone numbers, emails,
and Aadhaar-like IDs are masked before anything is logged or written to the audit trail
(`kavach.ingest.pii`), and raw media is deleted within a configurable retention window.
