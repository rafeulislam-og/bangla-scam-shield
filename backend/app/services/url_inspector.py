"""
Offline URL-Pattern Inspector for Bangla Scam Shield.

IMPORTANT SECURITY RULE:
- Strictly offline string/structure analysis only.
- NEVER opens, resolves, fetches, or visits any URL.
- NEVER performs external reputation or DNS lookups.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List
from urllib.parse import urlparse

OFFLINE_DISCLAIMER = "Offline pattern inspection only — live reputation has not been checked."

# Extract explicit URLs, www links, raw IP links, and bare domain links with common TLDs
URL_EXTRACT_RE = re.compile(
    r"(?i)\b("
    r"(?:https?://[^\s<>\"'\)\]]+)"
    r"|(?:www\.[^\s<>\"'\)\]]+)"
    r"|(?:(?:\d{1,3}\.){3}\d{1,3}(?::\d{1,5})?(?:/[^\s<>\"'\)\]]*)?)"
    r"|(?:(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+(?:"
    r"com|net|org|edu|gov|bd|com\.bd|gov\.bd|org\.bd|xyz|top|info|tk|ml|ga|cf|gq|"
    r"ly|me|io|co|link|click|site|online|vip|club|win|loan|app|buzz|icu|live|cc|gg|tv|in|uk"
    r")(?:/[^\s<>\"'\)\]]*)?)"
    r")"
)

IPV4_RE = re.compile(r"^(?:\d{1,3}\.){3}\d{1,3}$")

SHORTENER_DOMAINS = frozenset({
    "bit.ly", "tinyurl.com", "t.co", "goo.gl", "ow.ly", "is.gd", "buff.ly",
    "adf.ly", "rb.gy", "cutt.ly", "shorturl.at", "rebrand.ly", "s.id",
    "tiny.cc", "bl.ink", "lnkd.in", "shrtco.de", "clck.ru", "v.gd",
    "short.io", "t.ly", "urlz.fr", "bit.do", "mcaf.ee", "su.pr",
})

HIGH_RISK_TLDS = frozenset({
    "tk", "ml", "ga", "cf", "gq", "xyz", "top", "click", "buzz", "icu",
    "loan", "win", "vip", "work", "gq", "pw", "cc", "monster", "quest",
})

SUSPICIOUS_URL_KEYWORDS = (
    "verify", "kyc", "otp", "pin", "login", "signin", "secure-update",
    "account-update", "unlock", "suspend", "claim", "reward", "prize",
    "lottery", "bonus", "gift", "cashback", "win", "free-money", "refund",
)

# Official Bangladeshi financial/telecom brand domains (never flagged as lookalikes)
BRAND_OFFICIAL_DOMAINS = {
    "bkash": ("bkash.com",),
    "nagad": ("nagad.com.bd",),
    "rocket": ("dutchbanglabank.com",),
    "upay": ("upaybd.com",),
    "dbbl": ("dutchbanglabank.com",),
    "dutchbangla": ("dutchbanglabank.com",),
    "sonali": ("sonalibank.com.bd",),
    "islami": ("islamibankbd.com",),
    "brac": ("bracbank.com",),
    "citybank": ("thecitybank.com",),
    "grameenphone": ("grameenphone.com",),
    "robi": ("robi.com.bd",),
    "banglalink": ("banglalink.net",),
    "teletalk": ("teletalk.com.bd",),
}


def _clean_trailing_punctuation(raw_url: str) -> str:
    return raw_url.rstrip(".,;:!?\"'()[]{}")


def _is_official_domain(host: str, official_roots: tuple[str, ...]) -> bool:
    for root in official_roots:
        if host == root or host.endswith(f".{root}"):
            return True
    return False


def inspect_single_url(raw_url: str) -> Dict[str, Any]:
    """Perform strictly offline structural pattern inspection on a single URL."""
    cleaned = _clean_trailing_punctuation(raw_url.strip())
    has_scheme = bool(re.match(r"(?i)^https?://", cleaned))
    parse_target = cleaned if has_scheme else f"http://{cleaned}"
    parsed = urlparse(parse_target)

    host = (parsed.hostname or "").lower()
    scheme = parsed.scheme.lower() if has_scheme else "unspecified"
    path = parsed.path or "/"
    query = parsed.query or ""

    indicators: List[Dict[str, str]] = []

    is_shortened = host in SHORTENER_DOMAINS or any(
        host.endswith(f".{s}") for s in SHORTENER_DOMAINS
    )
    if is_shortened:
        indicators.append({
            "code": "SHORTENED_URL",
            "severity": "medium",
            "label": "Shortened URL service",
            "detail": f"'{host}' hides the final destination address.",
        })

    is_raw_ip = bool(IPV4_RE.match(host))
    if is_raw_ip:
        indicators.append({
            "code": "RAW_IP_URL",
            "severity": "high",
            "label": "Raw IP address link",
            "detail": "Uses a numeric IP address instead of a standard domain name.",
        })

    is_punycode = "xn--" in host
    if is_punycode:
        indicators.append({
            "code": "PUNYCODE_DOMAIN",
            "severity": "high",
            "label": "Punycode / IDN domain",
            "detail": "Contains 'xn--' encoding, which can be used in lookalike domains.",
        })

    if "@" in cleaned:
        indicators.append({
            "code": "AT_SYMBOL_IN_URL",
            "severity": "high",
            "label": "Embedded '@' in URL",
            "detail": "May obscure the true destination host after the '@' character.",
        })

    if has_scheme and scheme == "http":
        indicators.append({
            "code": "UNENCRYPTED_HTTP",
            "severity": "low",
            "label": "Unencrypted HTTP scheme",
            "detail": "Link uses plain HTTP rather than HTTPS.",
        })

    tld = host.rsplit(".", 1)[-1] if "." in host and not is_raw_ip else ""
    if tld in HIGH_RISK_TLDS:
        indicators.append({
            "code": "UNUSUAL_TLD",
            "severity": "medium",
            "label": f"Uncommon / frequently abused TLD (.{tld})",
            "detail": f"Top-level domain '.{tld}' is frequently seen in low-cost phishing campaigns.",
        })

    if not is_raw_ip and host.count(".") >= 3:
        indicators.append({
            "code": "EXCESSIVE_SUBDOMAINS",
            "severity": "medium",
            "label": "Deeply nested subdomains",
            "detail": "Multiple subdomain levels can mimic legitimate brand names.",
        })

    if host.count("-") >= 2:
        indicators.append({
            "code": "MULTIPLE_HYPHENS",
            "severity": "low",
            "label": "Hyphenated domain pattern",
            "detail": "Multiple hyphens in a domain are common in lookalike URLs.",
        })

    # Check brand-impersonation patterns in non-official domains
    full_lower = f"{host}{path}?{query}".lower()
    for brand, official_domains in BRAND_OFFICIAL_DOMAINS.items():
        if brand in host and not _is_official_domain(host, official_domains):
            indicators.append({
                "code": "BRAND_LOOKALIKE_DOMAIN",
                "severity": "high",
                "label": f"Possible '{brand}' lookalike domain",
                "detail": (
                    f"Domain mentions '{brand}' but does not match official domain(s) "
                    f"({', '.join(official_domains)})."
                ),
            })
            break

    matched_keywords = [kw for kw in SUSPICIOUS_URL_KEYWORDS if kw in full_lower]
    if matched_keywords:
        indicators.append({
            "code": "SENSITIVE_URL_KEYWORDS",
            "severity": "medium",
            "label": "Sensitive action keywords in URL",
            "detail": f"URL contains keywords: {', '.join(matched_keywords[:4])}.",
        })

    # Determine structural risk level (never claiming definitive maliciousness)
    severities = {ind["severity"] for ind in indicators}
    if "high" in severities or len(indicators) >= 3:
        pattern_risk = "elevated"
    elif "medium" in severities or len(indicators) >= 1:
        pattern_risk = "caution"
    else:
        pattern_risk = "standard"

    return {
        "raw_url": cleaned,
        "domain": host or cleaned,
        "scheme": scheme,
        "path": path,
        "has_query": bool(query),
        "is_shortened": is_shortened,
        "is_raw_ip": is_raw_ip,
        "is_punycode": is_punycode,
        "pattern_risk": pattern_risk,
        "indicators": indicators,
        "disclaimer": OFFLINE_DISCLAIMER,
    }


def extract_and_inspect_urls(text: str) -> List[Dict[str, Any]]:
    """Extract unique URLs from text and inspect their offline patterns."""
    if not text:
        return []
    seen = set()
    results: List[Dict[str, Any]] = []
    for match in URL_EXTRACT_RE.finditer(text):
        raw = _clean_trailing_punctuation(match.group(1))
        if not raw or len(raw) < 4:
            continue
        # Ignore decimals like 1.50 or phone-like numbers
        if re.fullmatch(r"\d+\.\d+", raw):
            continue
        key = raw.lower()
        if key in seen:
            continue
        seen.add(key)
        results.append(inspect_single_url(raw))
    return results
