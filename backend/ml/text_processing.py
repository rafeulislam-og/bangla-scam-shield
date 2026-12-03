"""
Text preprocessing, Unicode normalization, Bengali-aware tokenization helpers,
and heuristic language estimation for Bangla, Banglish, English, and mixed text.
"""

from __future__ import annotations

import hashlib
import re
import unicodedata
from typing import Dict

# Bengali Unicode block U+0980..U+09FF includes letters, vowel signs (kar),
# hasanta (virama), digits, and Bengali punctuation marks.
BENGALI_CHAR_RE = re.compile(r"[\u0980-\u09FF]")
BENGALI_DIGIT_TRANS = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")
LATIN_LETTER_RE = re.compile(r"[A-Za-z]")
WHITESPACE_RE = re.compile(r"\s+")
ZERO_WIDTH_RE = re.compile(r"[\u200B\u200C\u200D\uFEFF]")
PUNCT_STRIP_RE = re.compile(r"^[\W_]+|[\W_]+$")

# URL and entity patterns for ML feature normalization
URL_PATTERN = re.compile(
    r"(?i)\b((?:https?://|www\.)[^\s<>\"'\]]+|(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+(?:com|net|org|xyz|top|info|tk|ml|ga|cf|gq|bd|com\.bd|gov\.bd|ly|me|io|co|link|click|site|online|vip|club|win|loan|app|buzz|icu|live)(?:/[^\s<>\"'\]]*)?)"
)
IP_URL_PATTERN = re.compile(
    r"(?i)\b(?:https?://)?(?:\d{1,3}\.){3}\d{1,3}(?::\d{1,5})?(?:/[^\s<>\"'\]]*)?\b"
)
BD_PHONE_PATTERN = re.compile(r"(?<!\d)(?:\+?88)?01[3-9]\d{8}(?!\d)")
SHORTCODE_PATTERN = re.compile(r"(?<!\d)\d{4,6}(?!\d)")
EMAIL_PATTERN = re.compile(r"(?i)\b[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}\b")

# Bengali-safe word token pattern for scikit-learn TfidfVectorizer.
# Standard \b\w+\b splits Bengali words at every vowel mark (kar / hasanta).
# Matching contiguous U+0980..U+09FF characters (excluding danda U+0964/U+0965)
# keeps Bengali words intact while preserving Latin/Banglish words and special tokens.
BENGALI_SAFE_TOKEN_PATTERN = r"(?:__[A-Z_]+__|[\u0980-\u09FF]+|[a-zA-Z0-9]+(?:['-][a-zA-Z0-9]+)*)"

# Common Romanized Bengali (Banglish) lexical cues for heuristic language estimation.
BANGLISH_CUES = frozenset({
    "apnar", "apni", "tumi", "tomar", "amar", "amader", "taka", "tk", "korte",
    "korun", "koren", "kora", "hobe", "hoyeche", "hoise", "hoyese", "ache",
    "ase", "nai", "na", "ar", "ebong", "kintu", "jodi", "tahole", "ekhon",
    "ekhoni", "taratari", "druto", "shighroi", "bondho", "bondo", "chalu",
    "pathen", "pathan", "pathao", "din", "dao", "nibo", "niben", "paben",
    "pao", "jitechen", "jitesen", "jitun", "puruskar", "puroshkar", "bKash",
    "bkash", "nagad", "nogod", "roket", "upay", "sonali", "bangla", "desh",
    "dhonnobad", "dhoonnobad", "assalamu", "alaikum", "salam", "bhai", "vai",
    "apa", "apu", "kemon", "kmn", "valo", "bhalo", "acchen", "asen", "keno",
    "kothay", "kobe", "koto", "shob", "sob", "bistarito", "janun", "janen",
    "dekhun", "dekhen", "click", "linke", "accountti", "numberti", "simti",
    "bochor", "mashe", "mash", "rat", "sokal", "bikal", "ajke", "aj", "kal",
    "kalke", "karon", "jonno", "jonne", "theke", "sathe", "shathe", "diye",
    "niye", "hote", "pare", "paren", "lagbe", "dorkar", "proyojon", "somossa",
    "shomossa", "somadhan", "khata", "shudhu", "matro", "free", "bina",
    "mulle", "mulya", "chhar", "char", "dhamaka", "upohar", "grahok", "priyo",
    "priyo", "shommanito", "sommanito", "nischit", "nishchit", "jachai",
    "porikkha", "uttor", "shothik", "bhul", "vul", "gopon", "goponiyo",
    "shesh", "sesh", "shujog", "sujog", "aaj", "ei", "oi", "eta", "ota",
    "ami", "amra", "ora", "tara", "uni", "tini", "keu", "kichu", "kisu",
})


def normalize_unicode(text: str) -> str:
    """Normalize text to NFC Unicode while preserving Bengali script."""
    if not isinstance(text, str):
        return ""
    # NFC keeps precomposed Bengali characters consistent
    normalized = unicodedata.normalize("NFC", text)
    # Remove invisible BOM / zero-width spaces (keep standard spacing)
    normalized = ZERO_WIDTH_RE.sub("", normalized)
    normalized = WHITESPACE_RE.sub(" ", normalized).strip()
    return normalized


def normalize_for_dedup(text: str) -> str:
    """
    Create a canonical key for duplicate detection across datasets and splits.
    Converts Bengali digits to ASCII digits, lowercases Latin text, collapses
    whitespace, and strips outer punctuation.
    """
    cleaned = normalize_unicode(text).translate(BENGALI_DIGIT_TRANS).lower()
    cleaned = PUNCT_STRIP_RE.sub("", cleaned)
    cleaned = WHITESPACE_RE.sub(" ", cleaned).strip()
    return cleaned


def text_fingerprint(text: str) -> str:
    """Stable SHA-256 fingerprint of a deduplication-normalized message."""
    canonical = normalize_for_dedup(text)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def preprocess_for_ml(text: str) -> str:
    """
    Prepare a Bangla, Banglish, English, or mixed-language message for
    TF-IDF feature extraction while preserving linguistic patterns.
    """
    cleaned = normalize_unicode(text)
    if not cleaned:
        return ""

    # Preserve Bengali characters while standardizing digits for numeric patterns
    cleaned = cleaned.translate(BENGALI_DIGIT_TRANS)

    # Replace sensitive/high-cardinality entities with informative semantic tokens
    cleaned = IP_URL_PATTERN.sub(" __IP_URL__ ", cleaned)
    cleaned = URL_PATTERN.sub(" __URL__ ", cleaned)
    cleaned = EMAIL_PATTERN.sub(" __EMAIL__ ", cleaned)
    cleaned = BD_PHONE_PATTERN.sub(" __BD_PHONE__ ", cleaned)

    # Lowercase Latin characters (does not affect Bengali script)
    cleaned = cleaned.lower()
    # Keep uppercase markers intact for token pattern matching
    cleaned = (
        cleaned.replace("__ip_url__", "__IP_URL__")
        .replace("__url__", "__URL__")
        .replace("__email__", "__EMAIL__")
        .replace("__bd_phone__", "__BD_PHONE__")
    )
    cleaned = WHITESPACE_RE.sub(" ", cleaned).strip()
    return cleaned


def estimate_language(text: str) -> Dict[str, object]:
    """
    Estimate the language variety of a message using script ratios and a
    Romanized Bengali (Banglish) lexical cue list.

    Clearly flagged as an automated heuristic estimate, not perfect language ID.
    """
    cleaned = normalize_unicode(text)
    if not cleaned:
        return {
            "estimated_language": "Unknown",
            "is_estimate": True,
            "note": "Empty or non-textual input; language could not be estimated.",
            "script_breakdown": {
                "bengali_ratio": 0.0,
                "latin_ratio": 0.0,
                "banglish_cue_count": 0,
            },
        }

    # Remove URLs before counting script letters so links don't skew Bangla messages as Mixed
    text_no_urls = URL_PATTERN.sub(" ", cleaned)
    text_no_urls = EMAIL_PATTERN.sub(" ", text_no_urls)

    bengali_chars = len(BENGALI_CHAR_RE.findall(text_no_urls))
    latin_chars = len(LATIN_LETTER_RE.findall(text_no_urls))
    total_alpha = bengali_chars + latin_chars

    if total_alpha == 0:
        return {
            "estimated_language": "Unknown",
            "is_estimate": True,
            "note": "No Bengali or Latin letters detected; script-based estimate unavailable.",
            "script_breakdown": {
                "bengali_ratio": 0.0,
                "latin_ratio": 0.0,
                "banglish_cue_count": 0,
            },
        }

    bengali_ratio = round(bengali_chars / total_alpha, 4)
    latin_ratio = round(latin_chars / total_alpha, 4)

    latin_tokens = re.findall(r"[a-zA-Z]{2,}", text_no_urls.lower())
    banglish_matches = [tok for tok in latin_tokens if tok in BANGLISH_CUES]
    banglish_cue_count = len(banglish_matches)
    banglish_token_ratio = (
        banglish_cue_count / len(latin_tokens) if latin_tokens else 0.0
    )

    if bengali_ratio >= 0.80:
        estimated = "Bangla"
        note = "Script estimate: predominantly Bengali script."
    elif bengali_ratio >= 0.15 and latin_ratio >= 0.15:
        estimated = "Mixed"
        note = "Script estimate: contains substantial Bengali and Latin script (code-mixed)."
    elif latin_ratio >= 0.80:
        if banglish_cue_count >= 2 or (banglish_cue_count >= 1 and banglish_token_ratio >= 0.20):
            if banglish_token_ratio >= 0.35 or banglish_cue_count >= 3:
                estimated = "Banglish"
                note = "Heuristic estimate: Latin script with Romanized Bengali (Banglish) vocabulary."
            else:
                estimated = "Mixed"
                note = "Heuristic estimate: Latin script blending English and Romanized Bengali (Banglish)."
        else:
            estimated = "English"
            note = "Heuristic estimate: predominantly Latin script without strong Banglish cues."
    else:
        estimated = "Mixed"
        note = "Script estimate: mixed script composition."

    return {
        "estimated_language": estimated,
        "is_estimate": True,
        "note": note,
        "script_breakdown": {
            "bengali_ratio": bengali_ratio,
            "latin_ratio": latin_ratio,
            "banglish_cue_count": banglish_cue_count,
        },
    }
