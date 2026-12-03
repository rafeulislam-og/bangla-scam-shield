"""
Transparent Rule-Based Security Signal Engine for Bangla Scam Shield.

IMPORTANT:
- This module is SUPPLEMENTARY to the local Machine Learning classifier.
- It provides human-readable warning signals in Bangla, Banglish, and English.
- Brand names (bKash, Nagad, banks, telcos) are NEVER flagged as suspicious by themselves;
  context (credential requests, threats, prize claims, or lookalike URLs) is required.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Dict, List

from backend.app.services.url_inspector import extract_and_inspect_urls
from backend.ml.text_processing import normalize_unicode


@dataclass(frozen=True)
class SignalRule:
    rule_id: str
    category: str
    category_label: str
    severity: str  # "high" | "medium" | "low" | "info"
    title: str
    description: str
    pattern: re.Pattern[str]


# Compile multilingual rules (Bangla + Banglish + English)
SIGNAL_RULES: List[SignalRule] = [
    # --- A. CREDENTIAL REQUESTS ---
    SignalRule(
        rule_id="CRED_OTP_PIN",
        category="CREDENTIAL_REQUEST",
        category_label="Credential Request",
        severity="high",
        title="OTP / PIN / Secret Code Request",
        description="Message references or solicits a one-time password (OTP), PIN, or confidential security code.",
        pattern=re.compile(
            r"(?i)(?:"
            r"\b(?:otp|one[\s-]?time[\s-]?password|pin[\s-]?(?:number|code|no)?|cvv|cvc|mpin|tpin|password|passcode|secret[\s-]?code|verification[\s-]?code)\b"
            r"|(?:pin\s*(?:din|dao|pathan|pathen|share|bolun|send|enter|verify))"
            r"|(?:otp\s*(?:din|dao|pathan|pathen|share|bolun|send|enter|verify))"
            r"|(?:ওটিপি|পিন\s*(?:নম্বর|নাম্বার|কোড|দিন|পাঠান|শেয়ার|বলুন)?|পাসওয়ার্ড|পাসওয়ার্ড|গোপন\s*(?:কোড|নম্বর|পিন)|ভেরিফিকেশন\s*কোড|সিকিউরিটি\s*কোড)"
            r")"
        ),
    ),
    SignalRule(
        rule_id="CRED_CARD_ACCOUNT_VERIFY",
        category="CREDENTIAL_REQUEST",
        category_label="Credential Request",
        severity="high",
        title="Sensitive Card or Account Verification Request",
        description="Message asks for bank/card details, NID verification, or urgent account credential confirmation.",
        pattern=re.compile(
            r"(?i)(?:"
            r"\b(?:card\s*(?:number|details|info)|credit\s*card\s*(?:number|details)|bank\s*details|kyc\s*(?:update|verify|verification)|verify\s*(?:your\s*)?(?:account|identity|wallet|sim)|confirm\s*(?:your\s*)?(?:account|identity|pin))\b"
            r"|(?:account\s*(?:verify|jachai|update)\s*(?:korun|koren|korte))"
            r"|(?:nid\s*(?:verify|update|copy|number\s*pathan))"
            r"|(?:কার্ড\s*(?:নম্বর|নাম্বার|তথ্য)|একাউন্ট\s*(?:ভেরিফাই|যাচাই|আপডেট)\s*করুন|অ্যাকাউন্ট\s*(?:ভেরিফাই|যাচাই|আপডেট)|কেওয়াইসি|কেওয়াইসি\s*(?:আপডেট|ভেরিফাই)|তথ্য\s*হালনাগাদ)"
            r")"
        ),
    ),
    # --- B. URGENCY & THREATS ---
    SignalRule(
        rule_id="URG_ACCOUNT_SUSPEND",
        category="URGENCY_THREAT",
        category_label="Urgency & Threat",
        severity="high",
        title="Account Suspension or Closure Threat",
        description="Threatens that an account, wallet, or SIM will be blocked, locked, suspended, or closed.",
        pattern=re.compile(
            r"(?i)(?:"
            r"\b(?:account|wallet|sim|card|service)\s*(?:will\s*be\s*|has\s*been\s*|is\s*)?(?:blocked|suspended|locked|closed|deactivated|disabled|terminated|frozen)\b"
            r"|(?:(?:account|accountti|sim|simti|numberti)\s*(?:bondho|bondo|block|suspend)\s*(?:hoye\s*jabe|kora\s*hobe|hoise|hoyeche))"
            r"|(?:(?:একাউন্ট|অ্যাকাউন্ট|সিম|নাম্বার|কার্ড|ওয়ালেট|ওয়ালেট)(?:টি)?\s*(?:বন্ধ|ব্লক|স্থগিত|বাতিল)\s*(?:হয়ে\s*যাবে|হয়ে\s*যাবে|করা\s*হবে|হয়েছে|হয়েছে))"
            r"|(?:বন্ধ\s*হয়ে\s*যাবে|বন্ধ\s*হয়ে\s*যাবে|ব্লক\s*হয়ে\s*যাবে|ব্লক\s*হয়ে\s*যাবে)"
            r")"
        ),
    ),
    SignalRule(
        rule_id="URG_IMMEDIATE_ACTION",
        category="URGENCY_THREAT",
        category_label="Urgency & Threat",
        severity="medium",
        title="High-Pressure Urgency Language",
        description="Pressures the recipient to act immediately or within a tight deadline.",
        pattern=re.compile(
            r"(?i)(?:"
            r"\b(?:act\s*now|urgent(?:ly)?|immediately|last\s*chance|final\s*(?:warning|notice)|within\s*\d+\s*(?:hours?|hrs?|minutes?|mins?)|expires?\s*(?:today|soon|in\s*\d+))\b"
            r"|(?:ekhoni|taratari|druto|shighroi|shesh\s*shujog|sesh\s*sujog|24\s*ghontar?\s*moddhe)"
            r"|(?:এখনই|এখুনি|জরুরি|জরুরী|তাড়াতাড়ি|তাড়াতাড়ি|দ্রুত|শীঘ্রই|শেষ\s*সুযোগ|চূড়ান্ত\s*সতর্কতা|২৪\s*ঘণ্টার\s*মধ্যে|24\s*ঘণ্টার\s*মধ্যে|আজকের\s*মধ্যে)"
            r")"
        ),
    ),
    # --- C. PRIZE & REWARD BAIT ---
    SignalRule(
        rule_id="BAIT_LOTTERY_PRIZE",
        category="PRIZE_REWARD_BAIT",
        category_label="Prize & Reward Bait",
        severity="high",
        title="Lottery, Prize, or Unexpected Winnings Claim",
        description="Claims the recipient has won a lottery, cash prize, or unexpected giveaway.",
        pattern=re.compile(
            r"(?i)(?:"
            r"\b(?:lottery|jackpot|lucky\s*(?:winner|draw)|congratulations[\s,!]+you(?:'ve|\s+have)?\s*won|you\s*(?:have\s*)?won\s*(?:a\s*)?(?:prize|cash|tk|taka|bdt|\$|iphone|car)|claim\s*(?:your\s*)?(?:prize|reward|winnings|gift)|selected\s*as\s*(?:a\s*)?winner)\b"
            r"|(?:lottery|lotari|puruskar|puroshkar|jitechen|jitesen|jitun|bijoyi|upohar\s*jitechen|free\s*taka|bonus\s*jitechen)"
            r"|(?:লটারি|লটারী|পুরস্কার|পুরষ্কার|বিজয়ী|বিজয়ী|জিতেছেন|জিতে\s*নিন|অভিনন্দন.{0,30}(?:জিতেছেন|পুরস্কার|টাকা|বোনাস)|বোনাস\s*জিতেছেন|ফ্রি\s*টাকা|উপহার\s*জিতেছেন)"
            r")"
        ),
    ),
    # --- D. PAYMENT MANIPULATION ---
    SignalRule(
        rule_id="PAY_ADVANCE_FEE",
        category="PAYMENT_MANIPULATION",
        category_label="Payment Manipulation",
        severity="high",
        title="Advance Fee or Money Transfer Request",
        description="Requests an upfront fee, recharge, or money transfer to unlock a prize, loan, or service.",
        pattern=re.compile(
            r"(?i)(?:"
            r"\b(?:advance\s*fee|processing\s*fee|registration\s*fee|delivery\s*charge\s*(?:first|advance)|pay\s*(?:to\s*)?claim|send\s*money\s*(?:to|first|now)|transfer\s*(?:money|funds|tk|taka))\b"
            r"|(?:(?:taka|tk)\s*(?:pathan|pathen|pathao|send\s*korun|din)|send\s*money\s*korun|cash\s*in\s*korun|ogrim\s*(?:taka|fee|charge)|fee\s*dite\s*hobe|charge\s*pathan)"
            r"|(?:অগ্রিম\s*(?:টাকা|ফি|চার্জ)|রেজিস্ট্রেশন\s*ফি|প্রসেসিং\s*ফি|চার্জ\s*পাঠান|ফি\s*পাঠান|ফি\s*দিন|টাকা\s*পাঠান|টাকা\s*পাঠালে|সেন্ড\s*মানি\s*করুন|ক্যাশ\s*ইন\s*করুন)"
            r")"
        ),
    ),
    # --- E. BENIGN / PROMOTIONAL CUES (INFO LEVEL, NOT SUSPICIOUS) ---
    SignalRule(
        rule_id="PROMO_COMMERCIAL_OFFER",
        category="PROMOTIONAL_CUE",
        category_label="Promotional Pattern",
        severity="info",
        title="Commercial Offer / Marketing Language",
        description="Contains commercial discount, sale, package offer, or opt-out language common in marketing SMS.",
        pattern=re.compile(
            r"(?i)(?:"
            r"\b(?:discount|flat\s*\d+%|up\s*to\s*\d+%\s*off|promo\s*code|coupon|flash\s*sale|mega\s*sale|special\s*offer|data\s*pack|bundle\s*offer|dial\s*\*\d+#|reply\s*stop|unsubscribe|t&c\s*apply)\b"
            r"|(?:chhar|char|dhamaka\s*offer|mega\s*offer|internet\s*pack|minute\s*pack|dial\s*korun)"
            r"|(?:ডিসকাউন্ট|ছাড়|ছাড়|অফার|কুপন|প্যাক|ইন্টারনেট\s*অফার|ডায়াল\s*করুন|ডায়াল\s*করুন|মেগা\s*সেল|বিশেষ\s*অফার)"
            r")"
        ),
    ),
]

# Financial/telecom brand mentions — NEVER suspicious alone!
BRAND_MENTION_RE = re.compile(
    r"(?i)(?:\b(?:bkash|nagad|nogod|rocket|upay|dbbl|dutch[\s-]?bangla|sonali\s*bank|islami\s*bank|brac\s*bank|city\s*bank|ebl|grameenphone|robi|banglalink|teletalk|airtel)\b"
    r"|(?:বিকাশ|নগদ|রকেট|উপায়|উপায়|ডাচ[\s-]?বাংলা|সোনালী\s*ব্যাংক|ইসলামী\s*ব্যাংক|ব্র্যাক\s*ব্যাংক|গ্রামীণফোন|রবি|বাংলালিংক))"
)


def analyze_security_signals(text: str) -> Dict[str, Any]:
    """
    Evaluate transparent rule-based security signals and offline URL patterns.

    Returns structured signals, extracted URLs, and a contextual summary.
    """
    cleaned = normalize_unicode(text)
    if not cleaned:
        return {
            "signals": [],
            "warning_signal_count": 0,
            "promotional_cue_count": 0,
            "extracted_urls": [],
            "signal_categories": [],
        }

    signals: List[Dict[str, Any]] = []
    seen_ids = set()

    for rule in SIGNAL_RULES:
        matches = list(rule.pattern.finditer(cleaned))
        if matches and rule.rule_id not in seen_ids:
            seen_ids.add(rule.rule_id)
            matched_snippets = []
            for m in matches[:3]:
                snippet = m.group(0).strip()
                if snippet and snippet not in matched_snippets:
                    matched_snippets.append(snippet)

            signals.append({
                "id": rule.rule_id,
                "category": rule.category,
                "category_label": rule.category_label,
                "severity": rule.severity,
                "title": rule.title,
                "description": rule.description,
                "matched_terms": matched_snippets,
            })

    # Inspect URLs strictly offline
    extracted_urls = extract_and_inspect_urls(cleaned)
    for url_info in extracted_urls:
        for ind in url_info["indicators"]:
            sig_id = f"URL_{ind['code']}"
            if sig_id in seen_ids:
                continue
            seen_ids.add(sig_id)
            signals.append({
                "id": sig_id,
                "category": "URL_SIGNAL",
                "category_label": "URL Pattern Signal",
                "severity": ind["severity"],
                "title": ind["label"],
                "description": f"{ind['detail']} ({url_info['disclaimer']})",
                "matched_terms": [url_info["domain"]],
            })

    # Contextual financial brand impersonation check:
    # NEVER flags a brand name on its own — only when paired with a high/medium risk signal!
    warning_signals = [s for s in signals if s["severity"] in {"high", "medium"}]
    brand_matches = BRAND_MENTION_RE.findall(cleaned)
    if brand_matches and warning_signals:
        unique_brands = list(dict.fromkeys([b.strip() for b in brand_matches if b.strip()]))[:3]
        has_high_risk_context = any(
            s["category"] in {"CREDENTIAL_REQUEST", "URGENCY_THREAT", "PRIZE_REWARD_BAIT", "PAYMENT_MANIPULATION", "URL_SIGNAL"}
            for s in warning_signals
        )
        if has_high_risk_context:
            signals.append({
                "id": "CONTEXT_BRAND_RISK",
                "category": "CONTEXTUAL_IMPERSONATION",
                "category_label": "Contextual Brand Risk",
                "severity": "medium",
                "title": "Financial / Telecom Brand Mentioned Alongside Risk Signals",
                "description": (
                    "A known service name appears alongside credential, urgency, payment, or "
                    "suspicious link patterns. Brand names alone are normal, so verify via the official app."
                ),
                "matched_terms": unique_brands,
            })

    warning_count = sum(1 for s in signals if s["severity"] in {"high", "medium", "low"})
    promo_count = sum(1 for s in signals if s["severity"] == "info")
    categories = list(dict.fromkeys(s["category"] for s in signals))

    return {
        "signals": signals,
        "warning_signal_count": warning_count,
        "promotional_cue_count": promo_count,
        "extracted_urls": extracted_urls,
        "signal_categories": categories,
    }
