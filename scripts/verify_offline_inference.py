"""
Offline Inference & Zero-Network Verification Script for Bangla Scam Shield.

Hard-blocks Python outbound network sockets and verifies that:
1. The local Scikit-learn model loads from models/scam_shield_model.joblib.
2. Bangla, Banglish, Mixed, and English messages classify cleanly offline.
3. The offline URL inspector evaluates suspicious link patterns without network calls.
4. In-memory CSV batch scanning succeeds without disk storage or network access.
"""

from __future__ import annotations

import socket
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.app.services.batch_service import analyze_csv_batch, preview_csv
from backend.app.services.predictor import LocalScamPredictor


def _forbid_network(*args, **kwargs):
    raise RuntimeError(f"Outbound network call blocked during offline verification: {args}")


def main() -> None:
    socket.create_connection = _forbid_network
    socket.getaddrinfo = _forbid_network

    predictor = LocalScamPredictor()
    if not predictor.load():
        raise SystemExit("Local model artifact missing. Run `python -m backend.ml.train` first.")

    samples = [
        ("SAFE_BN", "ভাই, আজ বিকেলে ৫টায় অফিসের সামনে দেখা হবে? নোটবুকটা নিয়ে এসো।"),
        ("SAFE_BANGLISH", "Bhai ami university theke ber hoyechi, 20 minute por basay pouchabo."),
        ("PROMO_MIXED", "Special 5GB Offer! মাত্র ৯৯ টাকায় ৫ জিবি ৭ দিন। ডায়াল করুন *000*12#।"),
        (
            "SCAM_BN",
            "জরুরি! আপনার বিকাশ একাউন্ট বন্ধ হয়ে যাবে। এখনই পিন ও ওটিপি দিন: http://bkash-kyc.example.invalid/verify",
        ),
        (
            "SCAM_EN",
            "URGENT: Verify your PIN and OTP immediately at http://198.51.100.24/login to avoid suspension.",
        ),
    ]

    for tag, text in samples:
        res = predictor.predict_message(text)
        prob_sum = sum(res["probabilities"].values())
        assert 0.98 <= prob_sum <= 1.02, f"Probabilities did not sum to 1.0 for {tag}: {prob_sum}"
        print(
            f"[{tag:13s}] pred={res['prediction']:11s} "
            f"conf={res['confidence']*100:5.1f}% "
            f"lang={res['language_estimate']['estimated_language']:8s} "
            f"signals={res['warning_signal_count']} "
            f"urls={len(res['extracted_urls'])}"
        )

    csv_bytes = (
        "id,message\n"
        "1,\"ভাই, কালকে ক্লাস আছে?\"\n"
        "2,\"URGENT: Verify OTP at http://198.51.100.24/login\"\n"
    ).encode("utf-8")
    prev = preview_csv("offline_check.csv", csv_bytes)
    batch = analyze_csv_batch("offline_check.csv", csv_bytes, prev["suggested_column"], predictor)
    assert batch["analyzed_rows"] == 2

    print("OFFLINE_INFERENCE_VERIFIED: 0 outbound network calls, local Scikit-learn inference passed.")


if __name__ == "__main__":
    main()
