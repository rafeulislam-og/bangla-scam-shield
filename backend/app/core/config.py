"""Application settings and privacy-by-design constants."""

from __future__ import annotations

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]
MODELS_DIR = PROJECT_ROOT / "models"
MODEL_ARTIFACT_PATH = MODELS_DIR / "scam_shield_model.joblib"
MODEL_METADATA_PATH = MODELS_DIR / "model_metadata.json"
FRONTEND_DIST_DIR = PROJECT_ROOT / "frontend" / "dist"

APP_NAME = "BANGLA SCAM SHIELD API"
APP_VERSION = "1.0.0"

# Validation limits
MAX_MESSAGE_LENGTH = 4000
MIN_MESSAGE_LENGTH = 2
MAX_BATCH_ROWS = 500
MAX_CSV_BYTES = 5 * 1024 * 1024  # 5 MB

# Privacy invariant: never log submitted message contents
LOG_RAW_MESSAGES = False

SAFETY_DISCLAIMER = (
    "This tool provides an automated risk assessment for educational and informational "
    "purposes. It can produce false positives and false negatives. Always verify "
    "suspicious communication through official channels."
)


ALLOWED_ORIGINS = [
    "http://127.0.0.1:5173",
    "http://localhost:5173",
    "http://127.0.0.1:4173",
    "http://localhost:4173",
    "http://127.0.0.1:8000",
    "http://localhost:8000",
    "https://bangla-scam-shield.vercel.app",
]

