# BANGLA SCAM SHIELD

**SPOT THE TRAP. BEFORE YOU TAP.**

> **Developed by RAFEUL**

A local Machine Learning and NLP cybersecurity platform built to analyze **Bangla**, **Banglish**, **English**, and **code-mixed** SMS/messages and classify them into **SAFE / NORMAL**, **PROMOTIONAL**, or **SUSPICIOUS / POSSIBLE SCAM** — with zero external AI APIs and offline inference after initial setup.

---

## Table of Contents

1. [Project Overview](#01-project-overview)
2. [Key Features](#02-key-features)
3. [Technology Stack](#03-technology-stack)
4. [System Architecture](#04-system-architecture)
5. [Installation Guide](#05-installation-guide)
6. [How to Run the Project](#06-how-to-run-the-project)
7. [Machine Learning Pipeline](#07-machine-learning-pipeline)
8. [Dataset Information](#08-dataset-information)
9. [Model Performance](#09-model-performance)
10. [API Documentation](#10-api-documentation)
11. [Project Directory Guide](#11-project-directory-guide)
12. [Privacy & Security](#12-privacy--security)
13. [Known Limitations](#13-known-limitations)
14. [Troubleshooting](#14-troubleshooting)
15. [Future Development Roadmap](#15-future-development-roadmap)
16. [Documentation Index](#16-documentation-index)
17. [Developer Credit](#17-developer-credit)

---

## 01. Project Overview

**Bangla Scam Shield** is a full-stack, locally trained Machine Learning application focused on protecting Bangladeshi users from SMS phishing (smishing), fake mobile financial service alerts, lottery scams, and fraudulent communication.

- **Problem it solves**: Mobile financial services (bKash, Nagad, Rocket, banks) and telecom messages in Bangladesh blend **Bangla script**, **Romanized Banglish**, and **English**. Standard English-only spam filters miss localized scam tactics such as fake KYC suspension alerts, advance-fee lottery traps, and OTP/PIN solicitation written in Bangla or Banglish.
- **Why it was developed**: Built as a genuine, end-to-end AI/ML & cybersecurity engineering project — training real Scikit-learn models on genuine public datasets rather than wrapping third-party cloud LLM APIs.
- **Who can use it**: Everyday mobile users verifying suspicious messages, students and researchers studying Bangla/Banglish NLP classification, and developers inspecting explainable offline ML pipelines.
- **Zero External AI APIs**: No OpenAI, Gemini, Claude, or paid AI APIs. No API keys are required, and inference works fully offline once dependencies, datasets, and the model artifact are installed.

---

## 02. Key Features

All features below are implemented and verified in the current codebase:

- **Message Scanner (`/scan` & Overview preview)**: Paste SMS, WhatsApp, or email snippets (up to `4,000` characters) with `Ctrl + Enter` shortcut, Paste/Clear controls, character counter, and clearly labelled synthetic demo samples.
- **Multilingual Support**: Analyzes **Bangla**, **Banglish**, **English**, and **Mixed (code-mixed)** text with heuristic script/lexicon language estimation (explicitly labelled as an estimate).
- **3-Class Calibrated ML Classification**: Predicts **SAFE / NORMAL**, **PROMOTIONAL**, and **SUSPICIOUS / POSSIBLE SCAM** with 5-fold sigmoid-calibrated class probabilities.
- **Transparent Risk Signal Engine**: Supplementary Bangla/Banglish/English rule engine highlighting OTP/PIN credential requests, urgency/account suspension threats, lottery/prize bait, advance-fee payment manipulation, and contextual brand risk — without flagging financial brand names in isolation.
- **Offline URL Pattern Inspector**: Extracts links and evaluates domain structure, shortened URLs (`bit.ly`, `tinyurl.com`, etc.), raw IPv4 links, punycode (`xn--`), uncommon TLDs, and brand lookalikes **without visiting or resolving any URL**.
- **Batch CSV Scanner & Safe Export (`/batch`)**: Upload UTF-8/Latin-1 CSV files (up to `5 MB`, up to `500` rows analyzed in memory), auto-detect and select the message column, preview rows, filter by category or search term, and export UTF-8 BOM Excel-compatible CSV reports with spreadsheet formula-injection neutralization.
- **Model Lab (`/model-lab`)**: Live dashboard backed by `models/model_metadata.json` displaying real held-out test metrics, per-class precision/recall/F1, confusion matrix heatmap, per-source test breakdown, 3-model validation comparison, class/language distributions, and dataset attributions.
- **Privacy-Conscious Local Runtime**: Zero raw message logging (`LOG_RAW_MESSAGES = False`), zero permanent message storage, zero analytics trackers, and locally bundled Inter + Noto Sans Bengali fonts.

---

## 03. Technology Stack

Exact versions verified from `requirements.txt`, `frontend/package.json`, and the installed local environment:

### Frontend (`frontend/package.json`)
| Technology | Version (`package.json`) | Purpose |
|---|---:|---|
| React & React DOM | `^18.3.1` | Component UI & state management |
| TypeScript | `^5.6.3` | Strict static typing (`tsconfig.app.json`) |
| Vite | `^6.0.3` | Fast dev server, API proxy (`/api`), production bundler |
| React Router DOM | `^6.28.0` | Client-side routing across 6 views |
| CSS Modules & Custom CSS | Native | **Obsidian Red × Cyber Intelligence** styling |
| `@fontsource/inter` & `@fontsource/noto-sans-bengali` | `^5.1.1` | Offline bundled English & Bengali typography |
| Vitest & React Testing Library | `^2.1.8` / `^16.1.0` | Frontend automated tests (`jsdom`) |

### Backend (`requirements.txt` & verified `.venv`)
| Technology | Requirement | Verified Installed | Purpose |
|---|---:|---:|---|
| Python | `3.11+` | `3.12.10` | Core runtime |
| FastAPI | `>=0.115.0` | `0.165.0` | Local REST API & static SPA serving |
| Uvicorn (`standard`) | `>=0.32.0` | `0.55.0` | ASGI server (`127.0.0.1:8000`) |
| Pydantic | `>=2.9.0` | `2.14.4` | Strict request/response validation |
| `python-multipart` | `>=0.0.12` | `0.0.34` | In-memory multipart CSV uploads |
| Pytest & HTTPX | `>=8.3.0` / `>=0.27.0` | `9.2.0` / `0.29.0` | Backend & API test suite |

### Machine Learning & Data Processing
| Technology | Requirement | Verified Installed | Purpose |
|---|---:|---:|---|
| Scikit-learn | `>=1.5.0` | `1.9.1` | TF-IDF `FeatureUnion`, Naive Bayes, Logistic Regression, LinearSVC, `CalibratedClassifierCV` |
| Pandas | `>=2.2.0` | `3.1.2` | Dataset ingestion, validation, split management |
| NumPy | `>=1.26.0` | `2.5.5` | Numerical arrays & Brier score metrics |
| Joblib | `>=1.4.0` | `1.6.0` | Local model serialization (`scam_shield_model.joblib`) |
| PyArrow | `>=17.0.0` | `26.0.1` | Parquet dataset I/O |
| OpenPyXL & Requests | `>=3.1.5` / `>=2.32.0` | `3.1.5` / `2.34.2` | Initial dataset download & tabular import |

---

## 04. System Architecture

```mermaid
flowchart TD
    U[User Browser] --> FE[React + TypeScript Frontend<br/>Vite Dev :5173 or FastAPI Static :8000]
    FE -->|POST /api/analyze or /api/batch/analyze| API[FastAPI Local Backend<br/>backend/app/api/routes.py]
    API --> VAL[Pydantic v2 & CSV Limits Validation<br/>4000 chars / 5MB / 500 rows]
    VAL --> PREP[Unicode NFC & Bengali-Aware Text Processing<br/>backend/ml/text_processing.py]
    PREP --> LANG[Heuristic Language Estimator<br/>Bangla / Banglish / English / Mixed]
    PREP --> ML[Local Calibrated Scikit-learn Model<br/>Word 1-2 + Char 2-5 TF-IDF + Calibrated LogReg]
    PREP --> SIG[Supplementary Security Signal Engine<br/>backend/app/services/signal_engine.py]
    SIG --> URL[Offline URL Pattern Inspector<br/>backend/app/services/url_inspector.py<br/>Zero Outbound Network Calls]
    LANG --> RES[Result Assembler & Explanation Builder<br/>backend/app/services/predictor.py]
    ML --> RES
    SIG --> RES
    URL --> RES
    RES -->|JSON Verdict, Calibrated Probs, Signals & Advice| FE
    FE --> UI[Result Card, URL Patterns, Batch Table & Model Lab]
```

See [docs/ARCHITECTURE.md](./docs/ARCHITECTURE.md) for detailed component lifecycles and request diagrams.

---

## 05. Installation Guide

### Prerequisites
- **Python 3.11+** (verified on Python `3.12.10`)
- **Node.js 20+ LTS** (verified on Node.js `v22.14.0` and npm `10.9.2`)
- **Git** (optional for local cloning/version control)

### Step-by-Step Setup

1. **Navigate to the project root**:
   ```bash
   cd bangla-scam-shield
   ```
2. **Create and activate a Python virtual environment**:
   - Windows (PowerShell):
     ```powershell
     python -m venv .venv
     .\.venv\Scripts\Activate.ps1
     ```
   - macOS / Linux:
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```
3. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
4. **Install frontend dependencies**:
   ```bash
   cd frontend
   npm install
   cd ..
   ```
5. **Verify or prepare datasets and local model**:
   - Pre-trained local artifacts live in `models/scam_shield_model.joblib` and `models/model_metadata.json`.
   - To download genuine datasets from official sources and retrain locally from scratch:
     ```bash
     python -m backend.ml.datasets --download --prepare
     python -m backend.ml.train
     ```
6. **Environment configuration**:
   - **No `.env` file or API keys are required.** See [.env.example](./.env.example).

---

## 06. How to Run the Project

### Windows

- **Automated Setup (first time)**:
  ```bat
  setup_windows.bat
  ```
- **Start Complete Application (Backend `:8000` + Vite Dev Frontend `:5173`)**:
  ```bat
  run_windows.bat
  ```
  Or via PowerShell:
  ```powershell
  .\run_dev.ps1
  ```
- **Manual Single-Port Production Mode (Offline Ready)**:
  ```powershell
  cd frontend
  npm.cmd run build
  cd ..
  .\.venv\Scripts\uvicorn.exe backend.app.main:app --host 127.0.0.1 --port 8000
  ```
  Then open **http://127.0.0.1:8000** (or **http://127.0.0.1:5173** in Vite dev mode).

### macOS / Linux

- **Complete Application Launcher**:
  ```bash
  chmod +x run_dev.sh
  ./run_dev.sh
  ```
- **Manual Backend & Frontend Start**:
  ```bash
  # Terminal 1 — Backend API
  .venv/bin/uvicorn backend.app.main:app --host 127.0.0.1 --port 8000

  # Terminal 2 — Frontend Dev Server
  cd frontend && npm run dev
  ```

---

## 07. Machine Learning Pipeline

Implemented in `backend/ml/datasets.py`, `backend/ml/text_processing.py`, and `backend/ml/train.py`:

1. **Dataset Collection**: Downloads genuine datasets from Mendeley Data (`BTTC`), HuggingFace Hub (`Bengali SMS Smishing Dataset`), and UCI ML Repository (`UCI SMS Spam Collection`), with a `--import-file` offline import fallback.
2. **Validation & Label Mapping**: Drops empty/invalid text (<2 chars) and maps raw labels (`HAM`/`normal` → `SAFE`, `PROMO`/`promo` → `PROMOTIONAL`, `SPAM`/`smish` → `SUSPICIOUS`) while preserving original provenance columns.
3. **Leakage-Free Deduplication & Splitting**: Canonicalizes messages (`normalize_for_dedup`), hashes with SHA-256, removes `646` duplicates, preserves official HuggingFace partitions, stratifies unsplit datasets (`RANDOM_SEED = 42`), caps UCI English training rows at `1,200`, and asserts `0` train/val/test hash overlap.
4. **Bengali-Aware Preprocessing**: Applies Unicode NFC normalization, converts Bengali digits (`০-৯`) to ASCII (`0-9`), normalizes high-cardinality entities (`__IP_URL__`, `__URL__`, `__EMAIL__`, `__BD_PHONE__`), and uses a Bengali-safe token pattern (`[\u0980-\u09FF]+`) so vowel marks (*kar*) and *hasanta* never fracture Bengali words.
5. **Feature Extraction**: `FeatureUnion` combining **Word TF-IDF `(1, 2)`** (`max_features=45,000`, `40,835` learned terms) and **Character `char_wb` TF-IDF `(2, 5)`** (`max_features=65,000`, capturing Banglish spelling variation).
6. **3-Model Training & Calibration**: Trains Multinomial Naive Bayes (baseline), class-weighted Logistic Regression, and class-weighted LinearSVC — each wrapped in 5-fold sigmoid `CalibratedClassifierCV`.
7. **Validation-Only Selection**: Compares all three strictly on the `2,984`-sample validation split using `0.45×MacroF1 + 0.30×SuspRecall + 0.20×SuspPrecision − 0.05×SuspFPR`.
8. **Single-Pass Held-Out Evaluation & Serialization**: Evaluates the winner once on the `3,687`-sample unseen test split and saves `models/scam_shield_model.joblib` (`10.41 MB`) + `models/model_metadata.json`.

Full details: [docs/ML_PIPELINE.md](./docs/ML_PIPELINE.md) and [docs/MODEL_CARD.md](./docs/MODEL_CARD.md).

---

## 08. Dataset Information

| Dataset | Owner / Source | License | Raw Records | Used After Dedup/Cap | Split Strategy |
|---|---|---|---:|---:|---|
| **BTTC — Bangla Tri-class Text Corpus** | Tahmid et al., Green University of Bangladesh ([Mendeley Data](https://data.mendeley.com/datasets/5wrm959d6f/1), DOI `10.17632/5wrm959d6f.1`) | CC BY 4.0 | 10,283 | 10,096 | Stratified 70/15/15 (`train: 7,067`, `val: 1,514`, `test: 1,515`) |
| **Bengali SMS Smishing Dataset** | `shariul-islam` ([HuggingFace](https://huggingface.co/datasets/shariul-islam/bengali-sms-smishing-dataset)) | MIT | 7,005 | 6,983 | Official splits preserved (`train: 4,882`, `val: 700`, `test: 1,401`) |
| **UCI SMS Spam Collection** *(Supplementary)* | Almeida & Hidalgo ([UCI Repository](https://archive.ics.uci.edu/dataset/228/sms)) | CC BY 4.0 | 5,574 | 2,741 | Stratified; training capped at `1,200` (`val: 770`, `test: 771`) |
| **Combined Deduplicated Corpus** | — | — | **22,862** | **19,820** | **Train: `13,149` / Val: `2,984` / Test: `3,687`** (`0` overlap) |

Class distribution across the `19,820` processed records: **SAFE**: `8,669` | **PROMOTIONAL**: `5,366` | **SUSPICIOUS**: `5,785`.

Full citations & BTTC annotation methodology (`996` manual + `9,287` annotator-reviewed pseudo-labelled records): [docs/DATASETS_AND_ATTRIBUTION.md](./docs/DATASETS_AND_ATTRIBUTION.md).

---

## 09. Model Performance

### Validation Comparison (`2,984` samples)
| Model | Accuracy | Macro F1 | Susp. Recall | Susp. Precision | Susp. FPR | Brier Score | Status |
|---|---:|---:|---:|---:|---:|---:|---|
| Multinomial Naive Bayes (Baseline) | 93.90% | 93.41% | 90.17% | 92.81% | 2.44% | 0.0981 | Benchmark |
| **Word + Char TF-IDF Logistic Regression** | **95.68%** | **95.22%** | **93.79%** | 94.40% | 1.94% | 0.0731 | **Selected** |
| Word + Char TF-IDF Calibrated Linear SVM | 95.64% | 95.20% | 93.01% | **94.85%** | **1.76%** | **0.0670** | Benchmark |

### Held-Out Test Set (`3,687` unseen samples — Selected Model)
- **Accuracy**: `95.44%` | **Macro F1**: `95.11%` | **Macro Precision**: `95.41%` | **Macro Recall**: `94.84%`
- **Suspicious FPR**: `1.97%` (`52` FP) | **Suspicious FNR**: `5.51%` (`58` FN) | **Brier Score**: `0.0721`

| Class | Precision | Recall | F1 Score | Support |
|---|---:|---:|---:|---:|
| **SAFE** | 95.61% | 97.53% | 96.56% | 1,743 |
| **PROMOTIONAL** | 95.59% | 92.48% | 94.01% | 891 |
| **SUSPICIOUS** | 95.03% | 94.49% | 94.76% | 1,053 |

| Actual \ Predicted | SAFE | PROMOTIONAL | SUSPICIOUS |
|---|---:|---:|---:|
| **SAFE** | **1,700** | 20 | 23 |
| **PROMOTIONAL** | 38 | **824** | 29 |
| **SUSPICIOUS** | 40 | 18 | **995** |

---

## 10. API Documentation

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/api/health` | Local backend status, model readiness, `external_ai_apis: false`, `raw_message_logging: false` |
| `GET` | `/api/model-info` | Full real evaluation metadata from `models/model_metadata.json` |
| `POST` | `/api/analyze` | Single message local ML classification, security signals, and offline URL inspection |
| `POST` | `/api/batch/preview` | Safe in-memory CSV header & first-8-row preview (`multipart/form-data`, `.csv`, max `5 MB`) |
| `POST` | `/api/batch/analyze` | In-memory CSV batch analysis up to `500` rows (`file` + `column`) |

### Example Request (`POST /api/analyze`)
```json
{
  "message": "সতর্কতা: আপনার নগদ ওয়ালেট সাময়িকভাবে স্থগিত করা হয়েছে। ২৪ ঘণ্টার মধ্যে কেওয়াইসি আপডেট করতে আপনার পিন ও ওটিপি দিন: http://nagad-kyc-alert.top/update"
}
```

### Example Response (`200 OK`, verified live output)
```json
{
  "prediction": "SUSPICIOUS",
  "display_label": "SUSPICIOUS / POSSIBLE SCAM",
  "confidence": 0.9656,
  "probabilities": { "SAFE": 0.0106, "PROMOTIONAL": 0.0237, "SUSPICIOUS": 0.9656 },
  "language_estimate": { "estimated_language": "Bangla", "is_estimate": true },
  "warning_signal_count": 9,
  "extracted_urls": [
    {
      "raw_url": "http://nagad-kyc-alert.top/update",
      "domain": "nagad-kyc-alert.top",
      "pattern_risk": "elevated",
      "disclaimer": "Offline pattern inspection only — live reputation has not been checked."
    }
  ],
  "model_name": "Word + Char TF-IDF Logistic Regression",
  "model_version": "1.0.0"
}
```

Full endpoint schemas, validation rules, and error codes: [docs/API_REFERENCE.md](./docs/API_REFERENCE.md).

---

## 11. Project Directory Guide

| Path | Purpose |
|---|---|
| `frontend/src/pages/` | Six application pages (`OverviewPage`, `ScanMessagePage`, `BatchScanPage`, `ModelLabPage`, `HowItWorksPage`, `AboutPage`) |
| `frontend/src/components/` | Reusable UI components (`BrandLogo`, `Layout`, `ScannerPanel`, `ShieldRadarIllustration`, `Icons`) |
| `frontend/src/services/api.ts` | REST API client & formula-safe UTF-8 BOM CSV export helper |
| `frontend/src/data/demoSamples.ts` | Clearly labelled synthetic illustrative demo messages |
| `frontend/src/styles/` | Design tokens (`tokens.css`) and global dark cybersecurity theme (`global.css`) |
| `frontend/public/` | Original brand SVG suite (`favicon.svg`, `logo-icon.svg`, `logo-dark.svg`, `logo-light.svg`) |
| `backend/app/main.py` | FastAPI entrypoint, security headers, CORS, lifespan model loader, SPA fallback |
| `backend/app/api/routes.py` | All `/api/*` REST route handlers |
| `backend/app/core/config.py` | Centralized limits (`4,000` chars, `500` rows, `5 MB`), paths, and `LOG_RAW_MESSAGES = False` |
| `backend/app/schemas/analysis.py` | Strict Pydantic v2 request/response models |
| `backend/app/services/` | `predictor.py`, `signal_engine.py`, `url_inspector.py`, `batch_service.py` |
| `backend/ml/` | `text_processing.py`, `datasets.py`, `train.py` |
| `data/` | Official raw datasets (ignored by Git), processed parquet splits, `dataset_summary.json`, `data/README.md` |
| `models/` | `scam_shield_model.joblib`, `model_metadata.json`, `models/README.md` |
| `scripts/verify_offline_inference.py` | Socket-blocked offline ML & URL inspection verification script |
| `tests/backend/test_ml_and_api.py` | `13` Pytest backend, NLP, URL, and API tests |
| `frontend/src/test/App.test.tsx` | `4` Vitest + React Testing Library integration tests |
| `docs/` | Complete 10-document technical documentation suite |

Full tree & file responsibilities: [docs/PROJECT_STRUCTURE.md](./docs/PROJECT_STRUCTURE.md).

---

## 12. Privacy & Security

- **Local Processing**: When run locally (`127.0.0.1`), messages stay on your computer and are classified by your local Scikit-learn model.
- **No Raw Storage or Logging**: Messages and CSV uploads are processed strictly in memory and never logged or saved to disk.
- **Offline URL Inspection**: URLs are never visited, resolved, or queried against external services.
- **Honest Boundaries**: We do not claim "100% private" or "guaranteed scam detection." If hosted on a remote server later, messages will be transmitted to that hosting server. Always verify suspicious messages via official apps or helplines.

See [docs/PRIVACY_AND_SECURITY.md](./docs/PRIVACY_AND_SECURITY.md) and [SECURITY.md](./SECURITY.md).

---

## 13. Known Limitations

- **False Positives & False Negatives**: Held-out test FPR is `1.97%` and FNR is `5.51%`. Short transactional messages containing links or bank debit language can occasionally trigger borderline `SUSPICIOUS` scores.
- **Dataset Drift**: Scammers evolve quickly; BTTC masks PII (`XXXXX`) and UCI SMS reflects older international English SMS patterns (`82.11%` UCI suspicious recall vs `99.11%` on Bengali SMS Smishing).
- **Offline URL Scope**: Pattern inspection cannot identify live phishing sites hosted on normal-looking domains.
- **Heuristic Language Estimation**: Script + Banglish lexicon detection is an estimate, not a neural language detector.

---

## 14. Troubleshooting

Common issues (Python/Node paths, PowerShell execution policy `npm.cmd`, missing model artifact, port `8000`/`5173` conflicts, CSV encoding, Bengali fonts) and verified fixes are documented in [docs/TROUBLESHOOTING.md](./docs/TROUBLESHOOTING.md).

---

## 15. Future Development Roadmap

Planned future enhancements *(not yet implemented)*:

- Optional local quantized transformer benchmark (e.g., BanglaBERT / XLM-R fine-tuned offline) compared against the TF-IDF baseline.
- User-configurable decision threshold slider in Model Lab to explore precision-vs-recall trade-offs.
- Expanded Bangladeshi regional scam corpora and periodic retraining scripts.
- Optional browser extension or PWA offline wrapper pointing to a local/self-hosted API.

---

## 16. Documentation Index

- [System Architecture](./docs/ARCHITECTURE.md)
- [Project Structure Guide](./docs/PROJECT_STRUCTURE.md)
- [API Reference](./docs/API_REFERENCE.md)
- [ML Pipeline Guide](./docs/ML_PIPELINE.md)
- [Model Card](./docs/MODEL_CARD.md)
- [Datasets & Attribution](./docs/DATASETS_AND_ATTRIBUTION.md)
- [Privacy & Security](./docs/PRIVACY_AND_SECURITY.md)
- [Testing Guide](./docs/TESTING.md)
- [Troubleshooting Guide](./docs/TROUBLESHOOTING.md)
- [User Guide](./docs/USER_GUIDE.md)
- [Contributing](./CONTRIBUTING.md) | [Changelog](./CHANGELOG.md) | [Security Policy](./SECURITY.md)

---

## 17. Developer Credit

**Developed by RAFEUL**

**BANGLA SCAM SHIELD** — Independent Machine Learning Project.
