# Privacy & Security Architecture — Bangla Scam Shield

**Developed by RAFEUL**

---

## 1. Local Machine Learning Inference

When running locally on your computer (`http://127.0.0.1:8000` or `http://127.0.0.1:5173`):

- All submitted messages stay on your machine and are processed exclusively by your local FastAPI backend and the locally saved Scikit-learn pipeline (`models/scam_shield_model.joblib`).
- **Zero External AI APIs**: Confirmed via codebase audit and `/api/health` (`external_ai_apis: false`). No OpenAI, Gemini, Claude, Groq, or paid cloud AI APIs or keys exist in the codebase.
- **Offline Runtime**: After initial package installation and dataset/model setup, inference, rule evaluation, URL inspection, and batch CSV analysis work completely without internet access (verified by `scripts/verify_offline_inference.py` with outbound sockets hard-blocked).

---

## 2. Message Handling & Data Storage

- **No Permanent Message Storage**: Single-message scans (`POST /api/analyze`) and uploaded CSV files (`POST /api/batch/preview`, `POST /api/batch/analyze`) are processed strictly in RAM and discarded immediately after the HTTP response completes.
- **No Raw Message Logging**: `backend/app/core/config.py` defines `LOG_RAW_MESSAGES = False`. Backend loggers emit only lifecycle events (such as model load confirmation) and never log user text, request bodies, or CSV rows.
- **No Analytics or External Font CDNs**: Zero telemetry, cookies, or third-party trackers. Both `Inter` and `Noto Sans Bengali` fonts are bundled locally via `@fontsource`.

---

## 3. Offline URL Pattern Inspection

- Implemented in `backend/app/services/url_inspector.py` using Python's standard `urllib.parse` and static regex rules.
- **Never Visits Links**: The backend never opens sockets, resolves DNS, fetches web pages, or calls live URL reputation APIs.
- **Non-Clickable Display**: The frontend renders extracted URLs inside `<code>` tags — never as live clickable `<a href>` links — and displays the exact notice:
  > *"Offline pattern inspection only — live reputation has not been checked."*

---

## 4. Input Validation, Export Safety & HTTP Hardening

- **Single Message Limits**: `2` to `4,000` characters enforced by Pydantic v2 (`backend/app/schemas/analysis.py`).
- **CSV Upload Limits**: `.csv` extension enforced, max `5 MB` read cap (`MAX_CSV_BYTES`), `5,000`-row parse cap, `500`-message analysis cap (`MAX_BATCH_ROWS`).
- **CSV Formula Injection Protection**: `frontend/src/services/api.ts::buildBatchExportCsv` neutralizes leading `=`, `+`, `-`, `@`, `\t`, and `\r` characters with a leading apostrophe before exporting.
- **Security Headers**: `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, and `Referrer-Policy: no-referrer` are attached to every API response (`backend/app/main.py`).

---

## 5. Honest Privacy & Security Limitations

We intentionally avoid exaggerated promises such as *"100% private"* or *"guaranteed scam detection"*:

- **Remote Hosting Caveat**: If this app is deployed to a remote server later, messages submitted from a browser will traverse the network to and be processed by that server. Remote deployments must add HTTPS/TLS, strict CORS origins, and rate limiting.
- **False Positives & False Negatives**: Automated models can misclassify genuine alerts as suspicious (`1.97%` test FPR) or miss novel phishing templates (`5.51%` test FNR). Always verify unexpected financial or account requests directly through official apps or helplines.
- **Offline URL Limitations**: Structural URL inspection cannot detect compromised legitimate websites or newly registered phishing domains that follow ordinary naming patterns.
