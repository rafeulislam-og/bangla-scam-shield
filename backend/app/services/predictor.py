"""
Local ML Predictor Service for Bangla Scam Shield.

Loads the locally trained and calibrated Scikit-learn model artifact,
performs inference offline with zero third-party AI API calls, and pairs
calibrated ML probabilities with transparent rule-based warning signals.
"""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

import joblib

from backend.app.core.config import (
    MODEL_ARTIFACT_PATH,
    MODEL_METADATA_PATH,
    SAFETY_DISCLAIMER,
)
from backend.app.services.signal_engine import analyze_security_signals
from backend.ml.text_processing import estimate_language, normalize_unicode

DISPLAY_LABELS = {
    "SAFE": "SAFE / NORMAL",
    "PROMOTIONAL": "PROMOTIONAL",
    "SUSPICIOUS": "SUSPICIOUS / POSSIBLE SCAM",
}

HEADLINES = {
    "SAFE": "Likely normal message based on local ML classification.",
    "PROMOTIONAL": "Likely promotional or marketing content.",
    "SUSPICIOUS": "Potential scam or phishing indicators detected — treat with caution.",
}

SAFETY_NOTES = {
    "SAFE": (
        "No automated classifier can guarantee a message is 100% safe. "
        "Still stay cautious if an unexpected sender asks for money, links, or sensitive codes."
    ),
    "PROMOTIONAL": (
        "Promotional messages can sometimes imitate trusted brands or contain unverified offers. "
        "Verify the sender and official website before acting on discounts or links."
    ),
    "SUSPICIOUS": (
        "This message resembles scam or phishing patterns observed in training data and/or triggered "
        "security warning signals. Do not act on it without independent verification."
    ),
}

RECOMMENDED_ACTIONS = {
    "SAFE": [
        "Verify the sender if the message was unexpected.",
        "Never share OTPs, PINs, or passwords even if a message appears ordinary.",
        "Double-check any links before entering personal information.",
    ],
    "PROMOTIONAL": [
        "Verify the sender identity through the brand's official app or website.",
        "Avoid clicking shortened or unfamiliar links in unsolicited promotions.",
        "Use official opt-out channels if you do not wish to receive marketing messages.",
    ],
    "SUSPICIOUS": [
        "Do not click unknown or shortened links in this message.",
        "Never share OTP, PIN, password, CVV, or NID information with anyone.",
        "Verify any account alerts directly inside the official app or helpline.",
        "Do not transfer money, recharge, or pay advance fees based on unexpected messages.",
        "Report suspicious SMS or callers to your mobile operator or relevant authorities.",
    ],
}


class LocalScamPredictor:
    """Thread-safe local ML inference wrapper."""

    def __init__(
        self,
        model_path: Path = MODEL_ARTIFACT_PATH,
        metadata_path: Path = MODEL_METADATA_PATH,
    ) -> None:
        self.model_path = model_path
        self.metadata_path = metadata_path
        self._bundle: Optional[Dict[str, Any]] = None
        self._metadata: Optional[Dict[str, Any]] = None

    @property
    def is_loaded(self) -> bool:
        return self._bundle is not None

    @property
    def model_name(self) -> Optional[str]:
        return self._bundle.get("model_name") if self._bundle else None

    @property
    def model_version(self) -> Optional[str]:
        return self._bundle.get("model_version") if self._bundle else None

    def load(self) -> bool:
        """Load trained joblib model and evaluation metadata from local disk."""
        if self.metadata_path.exists():
            with open(self.metadata_path, "r", encoding="utf-8") as f:
                self._metadata = json.load(f)

        if not self.model_path.exists():
            self._bundle = None
            return False

        self._bundle = joblib.load(self.model_path)
        return True

    def get_metadata(self) -> Optional[Dict[str, Any]]:
        if self._metadata is None and self.metadata_path.exists():
            with open(self.metadata_path, "r", encoding="utf-8") as f:
                self._metadata = json.load(f)
        return self._metadata

    def _build_explanation(
        self,
        prediction: str,
        confidence: float,
        signals: List[Dict[str, Any]],
        extracted_urls: List[Dict[str, Any]],
    ) -> tuple[str, str]:
        warning_signals = [s for s in signals if s["severity"] in {"high", "medium", "low"}]
        promo_signals = [s for s in signals if s["severity"] == "info"]
        conf_pct = round(confidence * 100.0, 1)

        if warning_signals:
            titles = "; ".join(s["title"] for s in warning_signals[:3])
            if prediction == "SUSPICIOUS":
                return (
                    f"The local ML model classified this message as SUSPICIOUS ({conf_pct}% calibrated confidence), "
                    f"and the supplementary signal engine flagged {len(warning_signals)} warning signal(s): {titles}.",
                    "ml_and_signals",
                )
            return (
                f"The local ML model classified this message as {prediction} ({conf_pct}% calibrated confidence). "
                f"However, the supplementary signal engine noted {len(warning_signals)} caution signal(s) "
                f"({titles}) — please review those signals carefully.",
                "ml_and_signals",
            )

        if promo_signals and prediction == "PROMOTIONAL":
            return (
                f"The local ML model classified this message as PROMOTIONAL ({conf_pct}% calibrated confidence), "
                f"supported by commercial/marketing phrasing detected by the signal engine.",
                "ml_and_signals",
            )

        url_note = (
            f" {len(extracted_urls)} URL(s) were inspected offline for structural patterns."
            if extracted_urls
            else ""
        )
        return (
            f"No explicit rule-based warning keywords matched. The local ML model predicted {prediction} "
            f"({conf_pct}% calibrated confidence) because the message's word and character n-gram patterns "
            f"resemble {prediction.lower()} messages seen in its training data.{url_note}",
            "ml_pattern_only",
        )

    def predict_message(self, raw_text: str) -> Dict[str, Any]:
        """Run full staged local analysis on a single message."""
        if not self.is_loaded:
            if not self.load():
                raise RuntimeError(
                    "Local ML model artifact not found. Run `python -m backend.ml.train` first."
                )

        assert self._bundle is not None
        pipeline = self._bundle["pipeline"]
        class_order: List[str] = list(self._bundle["classes"])

        # Stage 01: Text normalization
        t0 = time.perf_counter()
        cleaned = normalize_unicode(raw_text)
        t1 = time.perf_counter()

        # Stage 02: Language variety estimation
        lang_estimate = estimate_language(cleaned)
        t2 = time.perf_counter()

        # Stage 03: Local calibrated ML inference
        proba_row = pipeline.predict_proba([cleaned])[0]
        raw_probs = {cls: float(prob) for cls, prob in zip(class_order, proba_row)}
        probabilities = {
            "SAFE": round(raw_probs.get("SAFE", 0.0), 4),
            "PROMOTIONAL": round(raw_probs.get("PROMOTIONAL", 0.0), 4),
            "SUSPICIOUS": round(raw_probs.get("SUSPICIOUS", 0.0), 4),
        }
        # Ensure exact prediction matches argmax of calibrated probabilities
        prediction = max(probabilities.keys(), key=lambda c: probabilities[c])
        confidence = probabilities[prediction]
        t3 = time.perf_counter()

        # Stage 04: Rule-based security signal & offline URL analysis
        signal_result = analyze_security_signals(cleaned)
        t4 = time.perf_counter()

        explanation, explanation_basis = self._build_explanation(
            prediction=prediction,
            confidence=confidence,
            signals=signal_result["signals"],
            extracted_urls=signal_result["extracted_urls"],
        )

        # Extra safety note if ML predicted SAFE/PROMOTIONAL but high-severity rule fired
        safety_note = SAFETY_NOTES[prediction]
        high_sev_signals = [s for s in signal_result["signals"] if s["severity"] == "high"]
        if prediction != "SUSPICIOUS" and high_sev_signals:
            safety_note = (
                "Although the ML model did not classify this as SUSPICIOUS, high-severity warning "
                "signals (such as credential, threat, or suspicious link cues) were detected. "
                "Verify through official channels before taking any action."
            )

        return {
            "prediction": prediction,
            "display_label": DISPLAY_LABELS[prediction],
            "summary_headline": HEADLINES[prediction],
            "confidence": confidence,
            "probabilities": probabilities,
            "language_estimate": lang_estimate,
            "signals": signal_result["signals"],
            "warning_signal_count": signal_result["warning_signal_count"],
            "extracted_urls": signal_result["extracted_urls"],
            "explanation": explanation,
            "explanation_basis": explanation_basis,
            "safety_note": safety_note,
            "recommended_actions": RECOMMENDED_ACTIONS[prediction],
            "disclaimer": SAFETY_DISCLAIMER,
            "model_name": self._bundle["model_name"],
            "model_version": self._bundle["model_version"],
            "processing_stages": {
                "text_processing_ms": round((t1 - t0) * 1000.0, 3),
                "language_check_ms": round((t2 - t1) * 1000.0, 3),
                "ml_inference_ms": round((t3 - t2) * 1000.0, 3),
                "signal_evaluation_ms": round((t4 - t3) * 1000.0, 3),
                "total_ms": round((t4 - t0) * 1000.0, 3),
            },
        }


# Shared singleton loaded once by FastAPI lifespan
predictor = LocalScamPredictor()
