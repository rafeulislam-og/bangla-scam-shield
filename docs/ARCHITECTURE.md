# System Architecture — Bangla Scam Shield

**Developed by RAFEUL**

---

## 1. Architectural Overview

Bangla Scam Shield follows a modular **two-tier local client–server architecture** designed for offline-capable Machine Learning inference with strict privacy isolation:

- **Presentation Tier (`frontend/`)**: React 18 + TypeScript + Vite single-page application styled with CSS Modules (`Obsidian Red × Cyber Intelligence`) and bundled local fonts (`Inter`, `Noto Sans Bengali`).
- **Application & ML Tier (`backend/`)**: FastAPI REST service loading a locally serialized Scikit-learn pipeline (`models/scam_shield_model.joblib`) once at startup via FastAPI's `lifespan` hook, paired with a supplementary rule-based security signal engine and an offline URL pattern inspector.

---

## 2. Frontend / Backend Communication

### Development Mode
- **Frontend**: Vite dev server at `http://127.0.0.1:5173` (`frontend/vite.config.ts`).
- **Proxy**: All `/api/*` requests from the browser are proxied by Vite directly to `http://127.0.0.1:8000` (no hardcoded backend hostname in frontend code).

### Offline Single-Port Production Mode
- After running `npm run build` in `frontend/`, static assets are emitted to `frontend/dist/`.
- `backend/app/main.py` detects `frontend/dist/index.html`, mounts `/assets`, and serves `index.html` as a safe SPA fallback for React Router deep links (`/scan`, `/batch`, `/model-lab`, `/how-it-works`, `/about`), allowing the entire application to run from `http://127.0.0.1:8000`.

### HTTP Security & CORS
- CORS origins are explicitly limited to local ports (`5173`, `4173`, `8000` on `127.0.0.1` / `localhost`) in `backend/app/core/config.py`.
- Response middleware in `backend/app/main.py` attaches `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, and `Referrer-Policy: no-referrer`.

---

## 3. Model Loading & Startup Lifecycle

```mermaid
sequenceDiagram
    participant U as Uvicorn / FastAPI
    participant L as Lifespan Hook (main.py)
    participant P as LocalScamPredictor (predictor.py)
    participant D as Local Disk (models/)

    U->>L: Start application
    L->>P: predictor.load()
    P->>D: Read model_metadata.json
    P->>D: joblib.load("scam_shield_model.joblib")
    D-->>P: Calibrated Scikit-learn Pipeline (10.41 MB)
    P-->>L: Loaded = True (ready in memory)
    U-->>U: Serve /api/* requests with ~1.8ms CPU inference
```

The model bundle is loaded **once** into memory as a process singleton (`predictor`), preventing disk I/O overhead on each request.

---

## 4. Single-Message Prediction Lifecycle (`POST /api/analyze`)

Every call to `LocalScamPredictor.predict_message(raw_text)` executes four timed, deterministic stages:

1. **Stage 01 — Text Normalization (`text_processing.normalize_unicode`)**:
   - Applies NFC Unicode normalization, strips zero-width invisible characters (`\u200B`, `\u200C`, `\u200D`, `\uFEFF`), and collapses redundant whitespace.
2. **Stage 02 — Language Variety Estimation (`text_processing.estimate_language`)**:
   - Strips URLs and email addresses so links do not skew Bengali text as `Mixed`.
   - Computes Bengali (`U+0980..U+09FF`) vs. Latin letter ratios and counts Romanized Bengali (`BANGLISH_CUES`) tokens to emit an explicit heuristic estimate (`Bangla`, `Banglish`, `English`, `Mixed`, or `Unknown`).
3. **Stage 03 — Local Calibrated ML Inference (`pipeline.predict_proba`)**:
   - Inside the serialized Scikit-learn `Pipeline`, `preprocess_for_ml` normalizes Bengali digits and replaces raw IPs/URLs/emails/BD phone numbers with semantic markers (`__IP_URL__`, `__URL__`, `__EMAIL__`, `__BD_PHONE__`).
   - `FeatureUnion` extracts Word `(1,2)` and Character `(2,5)` TF-IDF vectors (`105,835` total features) and scores them with 5-fold sigmoid-calibrated `LogisticRegression`.
   - Outputs calibrated probabilities for `SAFE`, `PROMOTIONAL`, and `SUSPICIOUS` and selects the `argmax` class.
4. **Stage 04 — Supplementary Security Signal & Offline URL Analysis (`signal_engine.analyze_security_signals`)**:
   - Evaluates compiled multilingual regex rules across credential requests, urgency/threats, lottery/prize bait, advance-fee manipulation, and benign commercial offers.
   - Runs `url_inspector.extract_and_inspect_urls` strictly offline via `urllib.parse` (zero DNS or HTTP requests).
   - Evaluates contextual brand risk **only** when a known Bangladeshi financial/telecom brand co-occurs with a high/medium warning signal.
5. **Stage 05 — Explainable Response Assembly (`predictor._build_explanation`)**:
   - Distinguishes transparently between `ml_and_signals` (explicit rule matches support/annotate the ML score) and `ml_pattern_only` (no keyword matched; classification stems solely from learned n-gram patterns).
   - Attaches category-specific safety notes, actionable safety steps, processing stage timings (`processing_stages`), and the educational risk disclaimer.

---

## 5. Batch CSV Processing Flow (`POST /api/batch/preview` & `/api/batch/analyze`)

- Uploaded `.csv` bytes are read strictly into RAM with a `5 MB` cap (`MAX_CSV_BYTES + 1`).
- `batch_service.decode_csv_bytes` tries `utf-8-sig`, `utf-8`, `cp1252`, and `latin-1`.
- `parse_csv_in_memory` caps parsing at `5,000` rows for memory protection; `analyze_csv_batch` processes up to `500` non-empty messages (`MAX_BATCH_ROWS`) through `LocalScamPredictor` and returns summary counts + per-row results without ever writing user data to disk.
- Client-side export (`frontend/src/services/api.ts::buildBatchExportCsv`) prepends a UTF-8 BOM (`\uFEFF`) for clean Bengali rendering in Excel and neutralizes leading spreadsheet formula prefixes (`=`, `+`, `-`, `@`).
