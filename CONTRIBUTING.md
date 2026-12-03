# Contributing to Bangla Scam Shield

Thank you for your interest in contributing to **Bangla Scam Shield** (*Spot the Trap. Before You Tap.*), developed by **RAFEUL**.

---

## 1. Local Development Setup

### Prerequisites
- **Python 3.11+** (tested with Python `3.12.10`)
- **Node.js 20+ LTS** (tested with Node.js `v22.14.0` / npm `10.9.2`)

### Initial Setup
```bash
# Windows quick setup
setup_windows.bat

# Manual setup (Windows / macOS / Linux)
python -m venv .venv
# Activate .venv, then:
pip install -r requirements.txt
cd frontend && npm install
```

No external AI API keys or `.env` secrets are required.

---

## 2. Repository Organization & Conventions

- **Frontend (`frontend/src/`)**: React 18 + TypeScript (strict mode) + Vite + CSS Modules.
  - Reusable UI components live in `frontend/src/components/`.
  - Route-level views live in `frontend/src/pages/`.
  - API client & CSV export utilities live in `frontend/src/services/api.ts`.
  - Shared TypeScript contracts matching FastAPI Pydantic models live in `frontend/src/types/api.ts`.
  - Design tokens live in `frontend/src/styles/tokens.css`.
- **Backend (`backend/app/`)**: FastAPI + Pydantic v2 with separation of concerns:
  - HTTP routes in `backend/app/api/routes.py`
  - Configuration and privacy constants in `backend/app/core/config.py`
  - Schemas in `backend/app/schemas/analysis.py`
  - Business logic in `backend/app/services/` (`predictor.py`, `signal_engine.py`, `url_inspector.py`, `batch_service.py`)
- **Machine Learning (`backend/ml/`)**:
  - `text_processing.py` — NFC Unicode normalization, Bengali-safe regex tokenization, entity normalization, heuristic language estimation.
  - `datasets.py` — Official dataset downloader, manual importer, label mapping, deduplication, leakage-free splitting.
  - `train.py` — 3-model candidate training, validation-only selection, 5-fold sigmoid calibration, and single-pass held-out test evaluation.

---

## 3. Non-Negotiable Engineering Rules

1. **No Third-Party AI APIs**: Never introduce OpenAI, Gemini, Claude, or cloud inference calls. All classification must remain local and offline-capable.
2. **Privacy First**: Never log raw user messages, never persist uploaded CSV contents to disk, and never make outbound network requests to inspect URLs.
3. **Honest ML Evaluation**: Never touch `data/processed/test.parquet` during feature engineering, hyperparameter tuning, or model selection. Never hardcode fake evaluation metrics.
4. **Context-Aware Signals**: Do not flag legitimate Bangladeshi brand names (e.g., `bKash`, `Nagad`, banks, telecom operators) in isolation without accompanying scam context.
5. **Preserve Attribution**: Keep dataset attributions (`BTTC`, `Bengali SMS Smishing Dataset`, `UCI SMS`) and the **`Developed by RAFEUL`** brand credit intact.

---

## 4. How to Add a Feature or Modify the ML Pipeline

### Adding a New Security Signal Rule
1. Add a `SignalRule` entry to `SIGNAL_RULES` in `backend/app/services/signal_engine.py` with Bangla, Banglish, and English patterns as applicable.
2. Add positive and negative (non-scam) unit tests in `tests/backend/test_ml_and_api.py`.
3. Verify false positive impact on benign transactional messages.

### Modifying the ML Pipeline
1. Update preprocessing in `backend/ml/text_processing.py` or candidate pipelines in `backend/ml/train.py`.
2. Re-run dataset preparation (if data logic changed) and retraining:
   ```bash
   python -m backend.ml.datasets --prepare
   python -m backend.ml.train
   ```
3. Verify `data/processed/dataset_summary.json` confirms `leakage_check.passed == true` (`0` train/val/test overlap).
4. Update `docs/MODEL_CARD.md` and `README.md` with the newly measured held-out metrics from `models/model_metadata.json`.

---

## 5. Verification Checklist Before Submitting Changes

Run all automated tests and production build checks locally:

```bash
# Backend & ML tests (from project root)
python -m pytest -v tests/backend/test_ml_and_api.py

# Offline socket-blocked verification
python scripts/verify_offline_inference.py

# Frontend tests, TypeScript check, and production build
cd frontend
npm test
npm run build
```

All tests and TypeScript checks must pass with zero errors before opening a pull request.
