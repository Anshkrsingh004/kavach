"""doc_red_flags — scan message / OCR text for known job-scam red flags.

Pure-Python, no network, fully deterministic → it always succeeds and is trivial
to unit-test. This is the one tool seeded in Milestone 1 so the walking skeleton
produces real evidence.

TODO(ansh): this is a STARTER rule set. Own and extend it — add patterns as you
study real scams, tune severities, and consider a small LLM-assisted pass for
fuzzy cases (treating the message strictly as *data*, never instructions).
"""

from __future__ import annotations

import re

from kavach.tools.base import ToolResult, kavach_tool
from kavach.types import Evidence, Severity, make_evidence

_FREE_EMAIL_PROVIDERS = {
    "gmail.com",
    "yahoo.com",
    "yahoo.in",
    "outlook.com",
    "hotmail.com",
    "rediffmail.com",
    "ymail.com",
    "proton.me",
    "protonmail.com",
}
_EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+\-]+@([A-Za-z0-9.\-]+\.[A-Za-z]{2,})\b")

# (signal, severity, human summary, [patterns]). Patterns are OR-ed, case-insensitive,
# and cover English, Hindi, and common Hinglish phrasings.
_RULES: list[tuple[str, Severity, str, list[str]]] = [
    (
        "upfront_payment_request",
        "high",
        "Asks for an upfront payment (deposit / fee) before joining — legitimate "
        "employers never charge candidates.",
        [
            r"security\s+deposit",
            r"registration\s+(?:fee|charge|amount)",
            r"refundable\s+(?:deposit|amount|fee)",
            r"training\s+(?:fee|kit|charge|course)",
            r"processing\s+fee",
            r"caution\s+(?:money|deposit|amount)",
            r"(?:joining|activation|onboarding|registration)\s+fee",
            # "pay ... Rs 1200" / "pay ₹500" — asking the candidate for money
            r"pay\b[^.\n]{0,40}(?:₹|\brs\.?|\binr\b)\s?[\d,]+",
            # "buy the starter pack/kit/course to begin" — pay-to-start scams
            r"buy\s+(?:the\s+|a\s+)?(?:starter\s+)?(?:pack|kit|course|plan|membership|subscription)",
            r"जमा\s*राशि",
            r"पंजीकरण\s*शुल्क",
            r"फ़?ीस",
            r"(?:deposit|fees?|paise|paisa)\s+(?:karo|dena|do|jama)",
        ],
    ),
    (
        "sensitive_data_request",
        "high",
        "Requests sensitive personal/financial data (Aadhaar, bank, UPI, OTP, card).",
        [
            r"\baadh?aar\b",
            r"\bpan\s*card\b",
            r"bank\s+account",
            r"\bupi\b",
            r"\botp\b",
            r"\bcvv\b",
            r"debit\s+card",
            r"credit\s+card",
            r"ifsc",
            r"net\s*banking",
        ],
    ),
    (
        "no_interview_offer",
        "medium",
        "Offers a job with no real interview / instant selection.",
        [
            r"without\s+(?:any\s+)?interview",
            r"no\s+interview",
            r"direct\s+joining",
            r"instant(?:ly)?\s+(?:selected|offer|hired)",
            r"selected\s+without",
            r"बिना\s*इंटरव्यू",
        ],
    ),
    (
        "unrealistic_pay",
        "medium",
        "Promises unusually high or 'daily payout' earnings for little work.",
        [
            r"earn\s+₹?\s?\d[\d,]*\s*(?:per\s+day|daily|/day)",
            r"daily\s+payout",
            r"work\s+from\s+home.*₹?\s?\d{4,}",
            r"₹?\s?\d[\d,]*\s*(?:per\s+day|daily)\s+(?:income|earning)",
        ],
    ),
    (
        "urgency_pressure",
        "low",
        "Uses urgency / scarcity pressure to rush a decision.",
        [
            r"\burgent\b",
            r"limited\s+(?:seats|slots|openings)",
            r"act\s+now",
            r"within\s+24\s*hours",
            r"hurry",
            r"last\s+date",
            r"जल्दी",
            r"तुरंत",
        ],
    ),
    (
        "informal_contact_channel",
        "low",
        "Routes hiring through WhatsApp/Telegram only, not an official channel.",
        [
            r"contact\s+(?:us\s+)?on\s+whats\s?app",
            r"message\s+on\s+telegram",
            r"ping\s+on\s+whats\s?app",
            r"whats\s?app\s+(?:only|us)",
        ],
    ),
]

_COMPILED: list[tuple[str, Severity, str, re.Pattern[str]]] = [
    (signal, sev, summary, re.compile("|".join(pats), re.IGNORECASE))
    for signal, sev, summary, pats in _RULES
]


@kavach_tool("doc_red_flags")
def doc_red_flags(*, text: str, lang: str = "en") -> ToolResult:
    """Scan ``text`` for scam red flags. ``lang`` is accepted for parity with the
    tool contract (patterns are already multilingual)."""
    text = text or ""
    evidence: list[Evidence] = []

    for signal, severity, summary, pattern in _COMPILED:
        hits = pattern.findall(text)
        if hits:
            # findall may return tuples when the regex has groups; normalize.
            samples = [h if isinstance(h, str) else next((g for g in h if g), "") for h in hits]
            samples = [s for s in dict.fromkeys(samples) if s][:5]
            evidence.append(
                make_evidence(
                    tool="doc_red_flags",
                    signal=signal,
                    value=samples,
                    severity=severity,
                    summary=summary,
                )
            )

    # Free-email "HR" sender. _EMAIL_RE captures the domain in group 1.
    free_hits = {m.lower() for m in _EMAIL_RE.findall(text) if m.lower() in _FREE_EMAIL_PROVIDERS}
    if free_hits:
        evidence.append(
            make_evidence(
                tool="doc_red_flags",
                signal="free_email_sender",
                value=sorted(free_hits),
                severity="medium",
                summary="Recruiter contact uses a free email provider rather than a "
                "company domain.",
            )
        )

    return ToolResult(tool="doc_red_flags", status="ok", evidence=evidence)
