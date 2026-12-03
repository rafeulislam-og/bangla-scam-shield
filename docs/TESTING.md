# Testing & Verification Guide — Bangla Scam Shield

**Developed by RAFEUL**

This guide documents every automated test suite, offline verification script, and production build command in the project, along with actual observed results.

---

## 1. Backend & ML Test Suite (`pytest`)

**File**: `tests/backend/test_ml_and_api.py` (configured via `pytest.ini`)

### Run Command
```bash
# Windows (PowerShell)
.\.venv\Scripts\python.exe -m pytest -v tests/backend/test_ml_and_api.py

# macOS / Linux
.venv/bin/python -m pytest -v tests/backend/test_ml_and_api.py
```

### Verified Coverage (`13 / 13 PASSED`)
1. `test_bengali_preprocessing_preserves_words_and_vowel_marks` — confirms Bengali vowel signs (*kar*) & *hasanta* stay intact and Bengali digits normalize to ASCII.
2. `test_banglish_preprocessing_and_language_estimation` — verifies Banglish cue matching and heuristic language labeling.
3. `test_english_and_mixed_preprocessing_and_language_estimation` — checks URL placeholder replacement (`__URL__`) and mixed-script detection.
4. `test_dedup_normalization_catches_formatting_variants` — checks zero-width cleanup & dedup equivalence.
5. `test_unified_label_mapping` — verifies `HAM/normal → SAFE`, `PROMO/promo → PROMOTIONAL`, `SPAM/smish → SUSPICIOUS`, invalid → `None`.
6. `test_prepared_dataset_summary_has_zero_leakage` — asserts `dataset_summary.json` has `>10,000` records and `0` train/val/test overlap.
7. `test_brand_name_alone_is_not_flagged_as_suspicious` — confirms mentioning `bKash` in an ordinary cash-out message produces `0` warning signals.
8. `test_multilingual_scam_signals_detected` — checks OTP/PIN, urgency threat, contextual brand risk, lottery bait, and advance-fee rules in Bangla & Banglish.
9. `test_offline_url_inspector_flags_suspicious_structures` — checks raw IP, shortened URL (`bit.ly`), punycode (`xn--`), lookalike domain, and offline disclaimer.
10. `test_official_brand_domain_not_flagged_as_lookalike` — confirms `https://www.bkash.com/help` is not flagged as a lookalike.
11. `test_local_ml_predictor_and_calibration` — verifies saved `.joblib` model loads offline and calibrated probabilities sum to `1.0`.
12. `test_fastapi_health_model_info_and_analyze` — tests `/api/health`, `/api/model-info`, `422` validation on blank text, and `200` live prediction.
13. `test_batch_csv_preview_analyze_and_validation` — tests CSV preview, 3-row batch scoring, and `400` rejection of non-CSV files.

---

## 2. Offline Socket-Blocked Inference Verification

**File**: `scripts/verify_offline_inference.py`

### Run Command
```bash
# Windows (PowerShell)
.\.venv\Scripts\python.exe scripts/verify_offline_inference.py

# macOS / Linux
.venv/bin/python scripts/verify_offline_inference.py
```

Monkeypatches `socket.create_connection` and `socket.getaddrinfo` to raise errors on any outbound network call, proving that local ML inference, URL pattern inspection, and in-memory CSV batch scanning operate 100% offline.

---

## 3. Frontend Unit & Integration Tests (`Vitest`)

**File**: `frontend/src/test/App.test.tsx` (configured via `frontend/vitest.config.ts`)

### Run Command
```bash
cd frontend
# Windows PowerShell: npm.cmd test
npm test
```

### Verified Coverage (`4 / 4 PASSED`)
1. Brand identity, tagline (`SPOT THE TRAP. BEFORE YOU TAP.`), `LOCAL ML READY` pill, and `Developed by RAFEUL` in footer.
2. Empty message validation alert, clicking a Bangla demo sample chip, analyzing via `/api/analyze`, rendering verdict/confidence/URL disclaimer, and resetting via **Clear**.
3. CSV upload preview, column selector, batch analysis, `Suspicious` filter tab, and formula-injection neutralization (`=CMD|calc` → `'=CMD|calc`) in `buildBatchExportCsv`.
4. Navigation across **Model Lab**, **How It Works**, and **About** pages (including `Developed by RAFEUL` credit on About).

---

## 4. TypeScript Type Check & Production Build

```bash
cd frontend
# Windows PowerShell: npm.cmd run build
npm run build
```

Runs `tsc -b && vite build`. Verified **PASSED** with `0` TypeScript errors and `63` bundled modules (`dist/index.html`, `dist/assets/*.js`, `dist/assets/*.css`, and offline `@fontsource` fonts).

---

## 5. Continuous Integration (`.github/workflows/ci.yml`)

GitHub Actions automatically runs:
- **Backend job** (Python `3.12`): `pip install -r requirements.txt`, `python -m pytest -v tests/backend/test_ml_and_api.py`, and `python scripts/verify_offline_inference.py`.
- **Frontend job** (Node `22`): `npm ci`, `npm test`, and `npm run build`.
