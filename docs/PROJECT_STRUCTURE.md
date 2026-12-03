# Project Structure Guide — Bangla Scam Shield

**Developed by RAFEUL**

This guide maps every directory and key file in the repository to its exact responsibility so a new developer can locate any component immediately.

---

## Complete Repository Tree

```text
bangla-scam-shield/
├── .github/
│   └── workflows/
│       └── ci.yml                       # GitHub Actions CI (Pytest, offline check, Vitest, Vite build)
├── backend/
│   ├── __init__.py
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                      # FastAPI app factory, CORS, security headers, SPA static serving
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   └── routes.py                # REST endpoints (/api/health, /api/model-info, /api/analyze, /api/batch/*)
│   │   ├── core/
│   │   │   ├── __init__.py
│   │   │   └── config.py                # Paths, size limits, CORS origins, LOG_RAW_MESSAGES=False
│   │   ├── schemas/
│   │   │   ├── __init__.py
│   │   │   └── analysis.py              # Strict Pydantic v2 request/response schemas
│   │   └── services/
│   │       ├── __init__.py
│   │       ├── predictor.py             # LocalScamPredictor singleton, calibration output & explanations
│   │       ├── signal_engine.py         # Multilingual (Bangla/Banglish/English) rule-based warning engine
│   │       ├── url_inspector.py         # Strictly offline URL structure & lookalike inspector
│   │       └── batch_service.py         # Safe in-memory CSV parsing, preview, and 500-row batch scoring
│   └── ml/
│       ├── __init__.py
│       ├── text_processing.py           # Unicode NFC, Bengali-safe regex tokenizer, dedup hash, language estimator
│       ├── datasets.py                  # Official dataset downloader, importer, label mapper, leakage-free splitter
│       └── train.py                     # 3-model candidate benchmark, calibration, selection & held-out evaluation
├── data/
│   ├── README.md                        # Dataset usage, reproduction commands, Git exclusion policy
│   ├── raw/                             # Downloaded original datasets (ignored by Git)
│   └── processed/
│       ├── dataset_summary.json         # Tracked summary of splits, counts, distributions & 0-leakage audit
│       ├── train.parquet                # Generated training split (13,149 rows; ignored by Git)
│       ├── validation.parquet           # Generated validation split (2,984 rows; ignored by Git)
│       └── test.parquet                 # Generated held-out test split (3,687 rows; ignored by Git)
├── docs/
│   ├── ARCHITECTURE.md                  # System architecture, request lifecycle & Mermaid diagrams
│   ├── PROJECT_STRUCTURE.md             # This file — complete repository map
│   ├── API_REFERENCE.md                 # Full HTTP endpoint specification & JSON examples
│   ├── ML_PIPELINE.md                   # End-to-end NLP & Scikit-learn training methodology
│   ├── MODEL_CARD.md                    # Formal model card, actual metrics, biases & limitations
│   ├── DATASETS_AND_ATTRIBUTION.md      # Genuine dataset citations, licenses & record counts
│   ├── PRIVACY_AND_SECURITY.md          # Data handling, offline guarantees & honest threat model
│   ├── TESTING.md                       # Backend, frontend, offline & browser test guide
│   ├── TROUBLESHOOTING.md               # Common setup, Windows PowerShell, port & CSV fixes
│   └── USER_GUIDE.md                    # Plain-language guide for everyday users
├── frontend/
│   ├── index.html                       # Document shell, favicon link, metadata
│   ├── package.json                     # React/Vite/TS/Vitest dependencies & scripts
│   ├── package-lock.json                # Locked npm dependency tree
│   ├── tsconfig.json                    # TypeScript project references
│   ├── tsconfig.app.json                # Strict app compiler config
│   ├── tsconfig.node.json               # Vite config compiler settings
│   ├── vite.config.ts                   # Vite build & /api proxy configuration
│   ├── vitest.config.ts                 # Vitest + jsdom test configuration
│   ├── public/
│   │   ├── favicon.svg                  # Custom geometric shield/chat favicon
│   │   ├── logo-icon.svg                # Standalone mark SVG
│   │   ├── logo-dark.svg                # Full horizontal dark-surface logo SVG
│   │   └── logo-light.svg               # Full horizontal light-surface logo SVG
│   └── src/
│       ├── main.tsx                     # App mount + offline Inter & Noto Sans Bengali font imports
│       ├── App.tsx                      # Router setup & startup /api/health + /api/model-info loading
│       ├── vite-env.d.ts                # Vite CSS Modules & client type declarations
│       ├── components/
│       │   ├── BrandLogo.tsx / .module.css              # Animated/static multi-variant SVG brand logo
│       │   ├── Icons.tsx                                # Original lightweight inline SVG icon set
│       │   ├── Layout.tsx / .module.css                 # Sticky nav, status pill, mobile drawer & RAFEUL footer
│       │   ├── ScannerPanel.tsx / .module.css           # Reusable scanner input, 5-stage progress & result panel
│       │   └── ShieldRadarIllustration.tsx / .module.css# Animated Overview hero cyber-shield graphic
│       ├── data/
│       │   └── demoSamples.ts                           # Clearly labelled illustrative demo messages
│       ├── pages/
│       │   ├── OverviewPage.tsx / .module.css           # Landing hero, live model metrics, preview scanner & features
│       │   ├── ScanMessagePage.tsx / .module.css        # Full message scanner workspace + category legend
│       │   ├── BatchScanPage.tsx / .module.css          # CSV upload, column picker, filter tabs & safe CSV export
│       │   ├── ModelLabPage.tsx / .module.css           # Held-out metrics, confusion matrix, 3-model comparison & attribution
│       │   ├── HowItWorksPage.tsx / .module.css         # 5-stage pipeline diagram & ML vs rule explanation
│       │   └── AboutPage.tsx / .module.css              # Mission, privacy honesty, stack, dark/light logo & RAFEUL credit
│       ├── services/
│       │   └── api.ts                                   # Fetch wrappers + formula-safe UTF-8 BOM CSV builder
│       ├── styles/
│       │   ├── tokens.css                               # Obsidian Red × Cyber Intelligence color & spacing variables
│       │   └── global.css                               # Base theme, grid backdrop, buttons, badges, reduced-motion rules
│       ├── test/
│       │   ├── setup.ts                                 # Testing Library jest-dom matchers
│       │   └── App.test.tsx                             # 4 frontend integration tests
│       └── types/
│           └── api.ts                                   # TypeScript interfaces mirroring Pydantic backend schemas
├── models/
│   ├── README.md                        # Model artifact documentation & retraining instructions
│   ├── scam_shield_model.joblib         # Serialized calibrated Scikit-learn model (10.41 MB)
│   └── model_metadata.json              # Real validation & held-out test metrics + provenance
├── scripts/
│   └── verify_offline_inference.py      # Socket-blocked offline ML & URL inspection test script
├── tests/
│   └── backend/
│       └── test_ml_and_api.py           # 13 Pytest backend, NLP, URL, and API endpoint tests
├── .env.example                         # Documents zero-env-var / zero-API-key design
├── .gitattributes                       # Cross-platform line-ending & binary rules
├── .gitignore                           # Excludes .venv, node_modules, dist, raw datasets; keeps model artifacts
├── CHANGELOG.md                         # Unreleased feature & fix log
├── CONTRIBUTING.md                      # Developer setup, rules & contribution checklist
├── DATASET_ATTRIBUTION.md               # Root attribution summary (synced with docs/DATASETS_AND_ATTRIBUTION.md)
├── MODEL_CARD.md                        # Root model card summary (synced with docs/MODEL_CARD.md)
├── PRIVACY.md                           # Root privacy summary (synced with docs/PRIVACY_AND_SECURITY.md)
├── README.md                            # Complete GitHub repository README
├── SECURITY.md                          # Security posture & responsible disclosure policy
├── pytest.ini                           # Pytest pythonpath & test discovery config
├── requirements.txt                     # Python backend & ML dependencies
├── setup_windows.bat                    # Automated Windows dependency & training setup
├── run_windows.bat                      # One-click Windows launcher (backend + frontend)
├── run_dev.ps1                          # PowerShell dev launcher with clean shutdown
└── run_dev.sh                           # macOS / Linux dev launcher
```

---

## Quick "Where Do I Edit...?" Reference

| Task | Primary File(s) |
|---|---|
| Add or tune a scam warning rule | `backend/app/services/signal_engine.py` |
| Add a URL pattern or official brand domain | `backend/app/services/url_inspector.py` |
| Adjust text cleaning, Banglish cues, or tokenization | `backend/ml/text_processing.py` |
| Add a dataset source or change split ratios | `backend/ml/datasets.py` |
| Tune ML hyperparameters or add candidate models | `backend/ml/train.py` |
| Change message/CSV validation limits or CORS | `backend/app/core/config.py` |
| Update API routes or response payloads | `backend/app/api/routes.py`, `backend/app/schemas/analysis.py`, `frontend/src/types/api.ts` |
| Edit UI colors, spacing, or dark grid theme | `frontend/src/styles/tokens.css`, `frontend/src/styles/global.css` |
| Edit demo message chips | `frontend/src/data/demoSamples.ts` |
