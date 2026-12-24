"""Deterministic, dependency-free entity extraction from message text.

This is the *cheap, reliable* first pass. The agent's ``extract`` node (Ansh's
code) can layer an LLM structured-output pass on top for the fuzzy bits
(company name, job title) — but emails/links/domains/phones/money are far more
reliably pulled with regexes than with a model, and they cost nothing.
"""

from __future__ import annotations

import re
from collections.abc import Iterable
from urllib.parse import urlparse

from kavach.types import Entities

_EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b")

# URLs with an explicit scheme, plus bare www.* hosts.
_URL_RE = re.compile(
    r"\b(?:https?://|www\.)[^\s<>()\[\]{}\"']+",
    re.IGNORECASE,
)

# Bare domains like "acme-careers.in" (letters/digits/hyphens, a dot, a TLD).
_BARE_DOMAIN_RE = re.compile(
    r"\b(?:[a-z0-9](?:[a-z0-9\-]{0,61}[a-z0-9])?\.)+[a-z]{2,}\b",
    re.IGNORECASE,
)

# Indian mobile numbers, optionally with +91 / 0 prefix and separators.
_PHONE_RE = re.compile(
    r"(?<!\d)(?:\+?91[\-\s]?|0)?[6-9]\d{4}[\-\s]?\d{5}(?!\d)",
)

# Money: ₹ / Rs / INR amounts, optionally followed by k/lakh/lac/crore.
_MONEY_RE = re.compile(
    r"(?:₹|\bRs\.?\b|\bINR\b)\s?[\d,]+(?:\.\d+)?\s?(?:k|lakhs?|lacs?|crores?|cr)?",
    re.IGNORECASE,
)

# TLDs we accept for bare-domain detection (keeps false positives like
# "etc.so" or "e.g" out while covering the common cases in job scams).
_COMMON_TLDS = {
    "com",
    "in",
    "co",
    "org",
    "net",
    "io",
    "ai",
    "info",
    "biz",
    "me",
    "xyz",
    "top",
    "online",
    "site",
    "club",
    "work",
    "jobs",
    "careers",
    "live",
    "app",
}


def _norm_domain(host: str) -> str:
    host = host.strip().lower().rstrip(".")
    if host.startswith("www."):
        host = host[4:]
    return host


def _is_plausible_domain(host: str) -> bool:
    tld = host.rsplit(".", 1)[-1] if "." in host else ""
    return tld in _COMMON_TLDS and len(host) <= 253


def _dedupe(seq: Iterable[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for item in seq:
        key = item.lower()
        if key not in seen:
            seen.add(key)
            out.append(item)
    return out


def extract_entities(text: str) -> Entities:
    """Pull the high-signal, regex-friendly entities out of ``text``.

    Returns an :class:`~kavach.types.Entities` dict with the keys this pass can
    fill. ``company_name`` / ``job_title`` are left for the LLM pass and omitted
    here. Always safe to call — never raises, never hits the network.
    """
    text = text or ""

    emails = _dedupe(_EMAIL_RE.findall(text))

    links: list[str] = []
    for raw in _URL_RE.findall(text):
        links.append(raw.rstrip(".,);]'\""))
    links = _dedupe(links)

    domains: list[str] = []
    # from emails
    for e in emails:
        domains.append(_norm_domain(e.split("@", 1)[1]))
    # from links
    for link in links:
        url = link if "://" in link else f"http://{link}"
        host = urlparse(url).netloc.split("@")[-1].split(":")[0]
        if host:
            domains.append(_norm_domain(host))
    # bare domains in prose
    for cand in _BARE_DOMAIN_RE.findall(text):
        host = _norm_domain(cand)
        if _is_plausible_domain(host):
            domains.append(host)
    domains = _dedupe(domains)

    phones = _dedupe(re.sub(r"[\-\s]", "", p) for p in _PHONE_RE.findall(text))

    money_matches = _dedupe(m.strip() for m in _MONEY_RE.findall(text))
    money_demanded = ", ".join(money_matches) if money_matches else None

    entities: Entities = {
        "emails": emails,
        "links": links,
        "domains": domains,
        "phone_numbers": phones,
        "money_demanded": money_demanded,
    }
    return entities
