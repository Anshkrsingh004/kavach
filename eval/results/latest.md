# Kavach evaluation — agent vs single-prompt baseline

- date: 2026-12-25  ·  commit: `e693ad6`
- dataset: `eval/dataset/v0.jsonl`  ·  n=50 (26 scam / 24 genuine)
- agent config: network_tools=False, llm_assist=off (deterministic)
- baseline model: groq:openai/gpt-oss-20b

| metric | agent | baseline |
| --- | --- | --- |
| scam catch rate (↑) | 100.0% | 100.0% |
| false-alarm rate (↓) | 16.7% | 16.7% |
| undetermined | 0 | 0 |
| latency p50 (ms) | 216 | 6518 |
| latency p95 (ms) | 314 | 6858 |

Cost: ₹0 (free tiers / local). The agent's default path makes no LLM calls.
