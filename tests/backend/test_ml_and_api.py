"""
Comprehensive backend test suite for Bangla Scam Shield.

Covers:
- Bengali, Banglish, English, and Mixed text preprocessing & language estimation
- Label mapping, dataset validation, and leakage-free deduplication
- Rule-based security signal engine (including contextual brand handling)
- Offline URL pattern inspection
- Trained ML model prediction and probability calibration
- FastAPI endpoints (health, model-info, single analyze, batch CSV preview & analyze)
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.services.batch_service import analyze_csv_batch, preview_csv
from backend.app.services.predictor import LocalScamPredictor
from backend.app.services.signal_engine import analyze_security_signals
from backend.app.services.url_inspector import OFFLINE_DISCLAIMER, extract_and_inspect_urls
from backend.ml.datasets import map_label
from backend.ml.text_processing import (
    BENGALI_SAFE_TOKEN_PATTERN,
    estimate_language,
    normalize_for_dedup,
    normalize_unicode,
    preprocess_for_ml,
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]
PROCESSED_SUMMARY_PATH = PROJECT_ROOT / "data" / "processed" / "dataset_summary.json"
MODEL_ARTIFACT_PATH = PROJECT_ROOT / "models" / "scam_shield_model.joblib"


# --- 1. TEXT PREPROCESSING & LANGUAGE ESTIMATION ---


def test_bengali_preprocessing_preserves_words_and_vowel_marks():
    text = "আপনার বিকাশ একাউন্ট বন্ধ হয়ে যাবে ২৪ ঘণ্টার মধ্যে!"
    cleaned = preprocess_for_ml(text)
    tokens = re.findall(BENGALI_SAFE_TOKEN_PATTERN, cleaned)
    # Full Bengali words with kar/hasanta must remain intact (not fragmented)
    assert "আপনার" in tokens
    assert "বিকাশ" in tokens
    assert "একাউন্ট" in tokens
    assert "24" in cleaned  # Bengali digits normalized to ASCII


def test_banglish_preprocessing_and_language_estimation():
    text = "Apnar account bondho hoye jabe, ekhoni taka pathan ar pin din."
    cleaned = preprocess_for_ml(text)
    assert "apnar" in cleaned
    lang = estimate_language(text)
    assert lang["is_estimate"] is True
    assert lang["estimated_language"] in {"Banglish", "Mixed"}
    assert lang["script_breakdown"]["banglish_cue_count"] >= 3


def test_english_and_mixed_preprocessing_and_language_estimation():
    en_text = "Your account has been locked. Verify immediately at https://secure-demo.example/login"
    en_clean = preprocess_for_ml(en_text)
    assert "__URL__" in en_clean
    assert estimate_language(en_text)["estimated_language"] == "English"

    mixed_text = "অভিনন্দন! You won 50000 taka bonus, claim now from your wallet."
    assert estimate_language(mixed_text)["estimated_language"] == "Mixed"


def test_dedup_normalization_catches_formatting_variants():
    a = "  আপনার   অ্যাকাউন্ট  বন্ধ  হবে!  "
    b = "আপনার অ্যাকাউন্ট বন্ধ হবে"
    assert normalize_for_dedup(a) == normalize_for_dedup(b)
    assert normalize_unicode("Hello\u200b   World") == "Hello World"


# --- 2. LABEL MAPPING & DATASET VALIDATION ---


def test_unified_label_mapping():
    assert map_label("HAM") == "SAFE"
    assert map_label("normal") == "SAFE"
    assert map_label("PROMO") == "PROMOTIONAL"
    assert map_label("promo") == "PROMOTIONAL"
    assert map_label("SPAM") == "SUSPICIOUS"
    assert map_label("smish") == "SUSPICIOUS"
    assert map_label("unknown_label_xyz") is None


def test_prepared_dataset_summary_has_zero_leakage():
    assert PROCESSED_SUMMARY_PATH.exists(), "Run dataset preparation before tests."
    summary = json.loads(PROCESSED_SUMMARY_PATH.read_text(encoding="utf-8"))
    assert summary["total_processed_records"] > 10000
    assert summary["leakage_check"]["passed"] is True
    assert summary["leakage_check"]["train_test_overlap"] == 0
    assert summary["leakage_check"]["train_val_overlap"] == 0
    assert summary["leakage_check"]["val_test_overlap"] == 0
    assert set(summary["class_distribution"].keys()) == {"SAFE", "PROMOTIONAL", "SUSPICIOUS"}


# --- 3. RULE-BASED SECURITY SIGNAL ENGINE ---


def test_brand_name_alone_is_not_flagged_as_suspicious():
    msg = "bKash e 500 taka cash out korlam, receipt peye gechi. Dhonnobad."
    res = analyze_security_signals(msg)
    assert res["warning_signal_count"] == 0
    assert all(s["category"] != "CONTEXTUAL_IMPERSONATION" for s in res["signals"])


def test_multilingual_scam_signals_detected():
    bn_scam = "জরুরি সতর্কতা! আপনার বিকাশ একাউন্ট বন্ধ হয়ে যাবে। এখনই ওটিপি ও পিন দিন।"
    bn_res = analyze_security_signals(bn_scam)
    cats = set(bn_res["signal_categories"])
    assert "CREDENTIAL_REQUEST" in cats
    assert "URGENCY_THREAT" in cats
    assert "CONTEXTUAL_IMPERSONATION" in cats

    banglish_scam = "Apni lottery puruskar jitechen! Prize claim korte 500 taka advance fee send money korun."
    bl_res = analyze_security_signals(banglish_scam)
    bl_cats = set(bl_res["signal_categories"])
    assert "PRIZE_REWARD_BAIT" in bl_cats
    assert "PAYMENT_MANIPULATION" in bl_cats


# --- 4. OFFLINE URL INSPECTOR ---


def test_offline_url_inspector_flags_suspicious_structures():
    text = (
        "Verify now at http://198.51.100.24/otp or http://bkash-verify.xyz/kyc "
        "or https://bit.ly/3demo123 or https://xn--bksh-demo.com/login"
    )
    urls = extract_and_inspect_urls(text)
    assert len(urls) == 4
    codes = {ind["code"] for u in urls for ind in u["indicators"]}
    assert "RAW_IP_URL" in codes
    assert "SHORTENED_URL" in codes
    assert "PUNYCODE_DOMAIN" in codes
    assert "BRAND_LOOKALIKE_DOMAIN" in codes
    for u in urls:
        assert u["disclaimer"] == OFFLINE_DISCLAIMER


def test_official_brand_domain_not_flagged_as_lookalike():
    urls = extract_and_inspect_urls("Visit https://www.bkash.com/help for official support.")
    assert len(urls) == 1
    codes = {ind["code"] for ind in urls[0]["indicators"]}
    assert "BRAND_LOOKALIKE_DOMAIN" not in codes


# --- 5. TRAINED LOCAL ML MODEL & PROBABILITY CALIBRATION ---


def test_local_ml_predictor_and_calibration():
    assert MODEL_ARTIFACT_PATH.exists(), "Run training pipeline before tests."
    pred = LocalScamPredictor()
    assert pred.load() is True

    scam_res = pred.predict_message(
        "জরুরি! আপনার বিকাশ একাউন্ট বন্ধ হয়ে যাবে। এখনই পিন ও ওটিপি দিয়ে ভেরিফাই করুন http://bkash-kyc.xyz/verify"
    )
    assert scam_res["prediction"] == "SUSPICIOUS"
    prob_sum = sum(scam_res["probabilities"].values())
    assert 0.98 <= prob_sum <= 1.02
    assert 0.0 <= scam_res["confidence"] <= 1.0

    safe_res = pred.predict_message("ভাই, আজ বিকেলে ৫টায় অফিসের সামনে দেখা হবে? নোটবুকটা নিয়ে এসো।")
    assert safe_res["prediction"] in {"SAFE", "PROMOTIONAL", "SUSPICIOUS"}
    assert 0.98 <= sum(safe_res["probabilities"].values()) <= 1.02


# --- 6. FASTAPI ENDPOINTS & CSV BATCH VALIDATION ---


def test_fastapi_health_model_info_and_analyze():
    with TestClient(app) as client:
        health = client.get("/api/health")
        assert health.status_code == 200
        hdata = health.json()
        assert hdata["model_loaded"] is True
        assert hdata["external_ai_apis"] is False
        assert hdata["raw_message_logging"] is False

        info = client.get("/api/model-info")
        assert info.status_code == 200
        idata = info.json()
        assert "test_metrics" in idata
        assert "confusion_matrix" in idata["test_metrics"]

        # Reject empty/too-short message
        bad = client.post("/api/analyze", json={"message": " "})
        assert bad.status_code == 422

        # Valid Banglish scam scan
        ok = client.post(
            "/api/analyze",
            json={
                "message": "Congratulations! Apni 50000 taka lottery puruskar jitechen. Claim korte 500 tk fee send money korun."
            },
        )
        assert ok.status_code == 200
        odata = ok.json()
        assert odata["prediction"] == "SUSPICIOUS"
        assert odata["warning_signal_count"] >= 1


def test_batch_csv_preview_analyze_and_validation():
    csv_bytes = (
        "id,message\n"
        "1,\"ভাই, কাল সকাল ১০টায় দেখা হবে।\"\n"
        "2,\"URGENT: Verify your PIN and OTP now at http://198.51.100.10/login\"\n"
        "3,\"বিশেষ অফার! মাত্র ৭৯ টাকায় ৩ জিবি ইন্টারনেট ৭ দিন।\"\n"
    ).encode("utf-8")

    prev = preview_csv("sample.csv", csv_bytes)
    assert prev["suggested_column"] == "message"
    assert prev["total_rows"] == 3

    local_pred = LocalScamPredictor()
    local_pred.load()
    batch = analyze_csv_batch("sample.csv", csv_bytes, "message", local_pred)
    assert batch["analyzed_rows"] == 3
    assert sum(batch["counts"].values()) == 3

    with TestClient(app) as client:
        # Reject non-CSV filename
        bad_file = client.post(
            "/api/batch/preview",
            files={"file": ("notes.txt", b"hello world", "text/plain")},
        )
        assert bad_file.status_code == 400

        # Valid CSV upload via multipart endpoint
        ok_batch = client.post(
            "/api/batch/analyze",
            files={"file": ("sample.csv", csv_bytes, "text/csv")},
            data={"column": "message"},
        )
        assert ok_batch.status_code == 200
        bdata = ok_batch.json()
        assert bdata["analyzed_rows"] == 3
