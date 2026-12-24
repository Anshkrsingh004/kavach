"""link_analyzer — rule-based URL risk signals (+ optional redirect check).

The rules are pure Python (no network), deterministic, and the bulk of the value.
Following redirects is off by default because fetching an attacker-controlled URL
is an SSRF risk; when enabled it's HEAD-only and guarded against private hosts.
"""

from __future__ import annotations

import ipaddress
from urllib.parse import urlparse

from kavach.config import get_settings
from kavach.tools.base import ToolResult, kavach_tool
from kavach.types import Evidence, Severity, make_evidence

# Common URL shorteners (hide the real destination).
_SHORTENERS = {
    "bit.ly",
    "tinyurl.com",
    "t.co",
    "goo.gl",
    "ow.ly",
    "is.gd",
    "buff.ly",
    "rebrand.ly",
    "cutt.ly",
    "shorturl.at",
    "rb.gy",
    "bitly.com",
    "shorte.st",
}
# TLDs disproportionately used for abuse / free throwaway domains.
_SUSPICIOUS_TLDS = {
    "top",
    "xyz",
    "click",
    "link",
    "gq",
    "tk",
    "ml",
    "cf",
    "ga",
    "work",
    "zip",
    "mov",
    "country",
    "kim",
    "loan",
    "rest",
    "fit",
    "monster",
    "quest",
    "cyou",
}


def _host(url: str) -> str:
    parsed = urlparse(url if "://" in url else f"http://{url}")
    return (parsed.hostname or "").lower()


def _is_ip(host: str) -> bool:
    try:
        ipaddress.ip_address(host)
        return True
    except ValueError:
        return False


def is_safe_to_fetch(url: str) -> bool:
    """SSRF guard: only http(s), and never a private/loopback/link-local host."""
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"}:
        return False
    host = (parsed.hostname or "").lower()
    if not host or host == "localhost" or host.endswith(".localhost"):
        return False
    try:
        ip = ipaddress.ip_address(host)
        return not (ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved)
    except ValueError:
        return True  # a regular domain name; resolution/SSRF still bounded by caller


def analyze_url(url: str) -> list[Evidence]:
    """Pure rule signals for a single URL."""
    url = (url or "").strip()
    parsed = urlparse(url if "://" in url else f"http://{url}")
    host = (parsed.hostname or "").lower()
    authority = parsed.netloc.lower()
    tld = host.rsplit(".", 1)[-1] if "." in host else ""
    ev: list[Evidence] = []

    def add(signal: str, value: object, severity: Severity, summary: str) -> None:
        ev.append(
            make_evidence(
                tool="link_analyzer",
                signal=signal,
                value=value,
                severity=severity,
                summary=summary,
                source=url,
            )
        )

    if parsed.scheme and parsed.scheme != "https":
        add(
            "no_https",
            parsed.scheme,
            "medium",
            "Link does not use HTTPS, so the connection isn't secure.",
        )
    if _is_ip(host):
        add(
            "ip_host",
            host,
            "high",
            "Link points at a raw IP address instead of a domain — a common phishing tell.",
        )
    if "@" in authority:
        add(
            "credential_in_url",
            authority,
            "high",
            "Link embeds an '@' in the address, which can disguise the real destination.",
        )
    if host in _SHORTENERS:
        add(
            "shortener", host, "low", "Link uses a URL shortener, which hides where it really goes."
        )
    if tld in _SUSPICIOUS_TLDS:
        add(
            "suspicious_tld",
            f".{tld}",
            "medium",
            f"Link uses the .{tld} domain, which is frequently abused for scams.",
        )
    if host.startswith("xn--") or ".xn--" in host:
        add(
            "punycode_host",
            host,
            "medium",
            "Link uses a punycode (internationalized) host that can mimic a real brand.",
        )
    if host.count(".") >= 4:
        add(
            "deep_subdomains",
            host,
            "low",
            "Link has many subdomains, sometimes used to look like an official site.",
        )
    return ev


def _redirect_chain(url: str, limit: int = 3) -> list[str]:
    import httpx

    chain: list[str] = []
    current = url
    for _ in range(limit):
        if not is_safe_to_fetch(current):
            break
        resp = httpx.head(current, follow_redirects=False, timeout=5.0)
        chain.append(str(resp.url))
        loc = resp.headers.get("location")
        if not (resp.is_redirect and loc):
            break
        current = str(resp.next_request.url) if resp.next_request else loc
    return chain


@kavach_tool("link_analyzer")
def link_analyzer(*, url: str) -> ToolResult:
    evidence = analyze_url(url)
    raw: dict[str, object] = {}

    if get_settings().link_follow_redirects and is_safe_to_fetch(url):
        try:
            chain = _redirect_chain(url)
            if len(chain) > 1:
                raw["redirect_chain"] = chain
                evidence.append(
                    make_evidence(
                        tool="link_analyzer",
                        signal="redirect_chain",
                        value=chain,
                        severity="info",
                        summary="Link redirects before reaching its destination.",
                        source=url,
                    )
                )
        except Exception as exc:  # network failure is non-fatal
            raw["redirect_error"] = repr(exc)

    return ToolResult(tool="link_analyzer", status="ok", evidence=evidence, raw=raw)
