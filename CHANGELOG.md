# Changelog

All notable changes to **Bangla Scam Shield** (*Developed by RAFEUL*) are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

---

## [Unreleased]

### Added
- **Local Machine Learning Pipeline (`backend/ml/`)**:
  - Genuine dataset downloader, manual importer, Unicode normalization, unified 3-class label mapping (`SAFE`, `PROMOTIONAL`, `SUSPICIOUS`), SHA-256 deduplication, and leakage-free splitting across BTTC (Mendeley Data, CC BY 4.0), Bengali SMS Smishing Dataset (HuggingFace, MIT), and capped UCI SMS Spam Collection (CC BY 4.0) totaling `19,820` deduplicated messages (`13,149` train / `2,984` validation / `3,687` held-out test).
  - Bengali-aware TF-IDF tokenization preserving Bengali vowel marks (*kar*) and *hasanta* alongside character n-grams `(2, 5)` for Banglish spelling variants.
  - Three calibrated Scikit-learn candidate models compared strictly on validation data: Multinomial Naive Bayes, Word + Char TF-IDF Logistic Regression (selected: `95.22%` Val Macro F1, `95.11%` Held-Out Test Macro F1), and Calibrated Linear SVM.
- **Supplementary Security Signal Engine & Offline URL Inspector (`backend/app/services/`)**:
  - Multilingual (Bangla, Banglish, English) detection of OTP/PIN credential requests, urgency/suspension threats, lottery/prize bait, advance-fee payment manipulation, and contextual brand risk without flagging brand names in isolation.
  - Strictly offline URL pattern inspector flagging shortened URLs, raw IP links, punycode (`xn--`), risky TLDs, and brand lookalikes without visiting or resolving URLs.
- **FastAPI Backend (`backend/app/`)**:
  - REST endpoints: `GET /api/health`, `GET /api/model-info`, `POST /api/analyze`, `POST /api/batch/preview`, `POST /api/batch/analyze`.
  - In-memory CSV batch processing (up to 5 MB / 500 messages), strict Pydantic v2 validation, security response headers, zero raw message logging, and SPA static serving for offline single-port execution.
- **React + TypeScript Frontend (`frontend/`)**:
  - Original **Obsidian Red × Cyber Intelligence** design system with custom SVG shield/chat/radar brand logo suite (`favicon.svg`, `logo-icon.svg`, `logo-dark.svg`, `logo-light.svg`) and bundled local `@fontsource/inter` and `@fontsource/noto-sans-bengali` fonts.
  - Six full pages: **Overview**, **Scan Message**, **Batch Scan**, **Model Lab**, **How It Works**, and **About**, with prominent **Developed by RAFEUL** credit.
  - Interactive 5-stage scan progress, calibrated probability breakdown, "Why this result?" transparency section, clearly labelled illustrative demo samples, CSV filtering, and UTF-8 BOM formula-safe CSV export.
- **Testing, Run Scripts & Documentation**:
  - `13` backend/ML Pytest tests (`tests/backend/test_ml_and_api.py`), `4` frontend Vitest integration tests (`frontend/src/test/App.test.tsx`), and `scripts/verify_offline_inference.py`.
  - Local launchers: `setup_windows.bat`, `run_windows.bat`, `run_dev.ps1`, `run_dev.sh`.
  - Complete GitHub documentation suite (`README.md`, `docs/*`, `CONTRIBUTING.md`, `SECURITY.md`, `.github/workflows/ci.yml`).

### Fixed
- Resolved Pandas 3.1 `ArrowExtensionArray` indexing incompatibility with Scikit-learn `CalibratedClassifierCV` in `backend/ml/train.py`.
- Updated client-side script preview in `ScannerPanel.tsx` to strip URLs/emails before counting script letters so Bangla messages with links estimate cleanly as `Bangla (estimate)`.
- Updated `Promotional (Mixed)` demo sample in `demoSamples.ts` to use genuine Bangla + English code-mixed text.
- Fixed ultra-narrow mobile (`320×568`) header spacing in `Layout.module.css` and `BrandLogo.module.css` so the mobile menu button stays completely unclipped inside the viewport.
