"""domain_check — look-alike (typosquat) detection + WHOIS age + DNS signals.

Look-alike detection is pure and always runs. WHOIS/DNS are network calls that
fail soft (and are skipped entirely when ``enable_network_tools`` is off, e.g. in
tests) — the tool still returns ``ok`` with whatever it could determine, never raises.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any

from kavach.config import get_settings
from kavach.tools.base import ToolResult, kavach_tool
from kavach.types import Evidence, make_evidence

# Brands commonly impersonated in Indian job scams (employers, banks, popular apps).
_BRANDS = {
    "amazon",
    "flipkart",
    "google",
    "microsoft",
    "apple",
    "meta",
    "facebook",
    "infosys",
    "wipro",
    "tcs",
    "accenture",
    "cognizant",
    "capgemini",
    "zoho",
    "paytm",
    "phonepe",
    "swiggy",
    "zomato",
    "reliance",
    "jio",
    "airtel",
    "hdfc",
    "icici",
    "axis",
    "kotak",
    "byju",
    "unacademy",
    "myntra",
    "ola",
    "uber",
    "deloitte",
    "ibm",
    "oracle",
    "adobe",
    "netflix",
    "linkedin",
    "naukri",
    "indeed",
    "foundit",
    "genpact",
    "hcl",
}
_LOOKALIKE_THRESHOLD = 82  # rapidfuzz ratio (0-100)


def _sld(domain: str) -> str:
    """Second-level label, e.g. 'flipcart' from 'careers.flipcart.top'."""
    parts = domain.lower().strip().strip(".").split(".")
    return parts[-2] if len(parts) >= 2 else (parts[0] if parts else "")


def detect_lookalike(domain: str) -> dict[str, Any] | None:
    """Return the closest impersonated brand if the domain *resembles* but isn't
    exactly a known brand (typosquat), else None. Needs the `tools` extra
    (rapidfuzz); degrades to None if it isn't installed."""
    try:
        from rapidfuzz import fuzz
    except ImportError:
        return None

    sld = _sld(domain)
    if not sld or sld in _BRANDS:  # empty or an exact brand -> not a look-alike
        return None
    best: dict[str, Any] | None = None
    for brand in _BRANDS:
        score = fuzz.ratio(sld, brand)
        if score >= _LOOKALIKE_THRESHOLD and (best is None or score > best["score"]):
            best = {"brand": brand, "score": round(score, 1), "sld": sld}
    return best


def _domain_age_days(domain: str) -> int | None:
    try:
        import whois

        created = whois.whois(domain).creation_date
        if isinstance(created, list):
            created = created[0] if created else None
        if isinstance(created, datetime):
            return (datetime.now() - created.replace(tzinfo=None)).days
    except Exception:
        return None
    return None


def _dns_signals(domain: str) -> dict[str, bool | None]:
    import dns.resolver

    out: dict[str, bool | None] = {"has_mx": None, "spf": None}
    try:
        out["has_mx"] = len(dns.resolver.resolve(domain, "MX")) > 0
    except Exception:
        out["has_mx"] = None
    try:
        txt = dns.resolver.resolve(domain, "TXT")
        out["spf"] = any("v=spf1" in rec.to_text().lower() for rec in txt)
    except Exception:
        out["spf"] = None
    return out


@kavach_tool("domain_check")
def domain_check(*, domain: str) -> ToolResult:
    domain = (domain or "").strip().lower()
    evidence: list[Evidence] = []
    raw: dict[str, Any] = {}

    look = detect_lookalike(domain)
    if look:
        evidence.append(
            make_evidence(
                tool="domain_check",
                signal="lookalike_match",
                value=look,
                severity="high",
                summary=f"Domain closely resembles '{look['brand']}' — possible impersonation.",
            )
        )

    if get_settings().enable_network_tools and domain:
        age = _domain_age_days(domain)
        raw["age_days"] = age
        if age is not None and age < 90:
            evidence.append(
                make_evidence(
                    tool="domain_check",
                    signal="domain_age_days",
                    value=age,
                    severity="high",
                    summary=f"Domain is only {age} days old; scam sites are typically brand new.",
                )
            )
        dns_sig = _dns_signals(domain)
        raw.update(dns_sig)
        if dns_sig["has_mx"] is False:
            evidence.append(
                make_evidence(
                    tool="domain_check",
                    signal="no_mx",
                    value=False,
                    severity="low",
                    summary="Domain has no mail servers, unusual for a real employer.",
                )
            )

    return ToolResult(tool="domain_check", status="ok", evidence=evidence, raw=raw)
