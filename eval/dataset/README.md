# Evaluation dataset

**All messages here are synthetic / illustrative** — composed to resemble real job-scam
and genuine-recruiting patterns. They contain no real people, companies, emails, phone
numbers, or links (any that appear are fabricated). `v0.jsonl` is the v1 gold set (~50
items); grow it over time and keep the label balance roughly even.

## Row schema (JSONL)
```json
{"id": "...", "channel": "telegram|web", "lang": "en|hi",
 "input": {"text": "..."}, "label": "scam|genuine", "scam_type": "...|null"}
```

## Labeling rubric
- **scam** — exhibits at least one hard fraud signal a real employer never does:
  asking the candidate for money (deposit/registration/training/processing/courier fee),
  requesting sensitive data (Aadhaar/bank/UPI/OTP/PAN) to "activate" a job, offer with no
  interview / instant selection, unrealistic "daily payout" earnings, impersonation
  (look-alike brand/domain), or hiring conducted only over WhatsApp/Telegram with urgency.
- **genuine** — a legitimate recruiting message: interview invites, assessments, offers,
  onboarding. A few "hard" genuine cases intentionally mention bank/PAN for *post-offer*
  payroll/ID setup or say "selected for" — these can trip rule-based checks and keep the
  measured **false-alarm rate honest** rather than rigged to zero.

## Notes
- Keep it balanced and diverse (patterns, channel, language).
- Never add real victims' messages or real PII.
