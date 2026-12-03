# Troubleshooting Guide — Bangla Scam Shield

**Developed by RAFEUL**

Practical, verified fixes for common setup and runtime issues.

---

## 1. Windows PowerShell Blocks `npm` (`PSSecurityException`)

**Symptom**:
```text
npm : File ...\npm.ps1 cannot be loaded because running scripts is disabled on this system.
```
**Fix**: Invoke `npm.cmd` instead of `npm` inside PowerShell:
```powershell
cd frontend
npm.cmd install
npm.cmd test
npm.cmd run build
```
*(All provided Windows scripts — `setup_windows.bat`, `run_windows.bat`, and `run_dev.ps1` — already use `npm.cmd`.)*

---

## 2. `python` Opens Microsoft Store or Fails With "The file cannot be accessed by the system"

**Symptom**: Windows App Execution Aliases intercept `python.exe`.  
**Fix**:
1. Install Python 3.11+ from python.org or via `winget install --id Python.Python.3.12 -e`.
2. Use the direct interpreter path or the project virtualenv:
   ```powershell
   .\.venv\Scripts\python.exe --version
   ```

---

## 3. `ModuleNotFoundError: No module named 'backend'` When Running Pytest

**Symptom**: Running `pytest` outside the project root fails to import `backend`.  
**Fix**: Run from `bangla-scam-shield/` (where `pytest.ini` sets `pythonpath = .`) using:
```bash
python -m pytest -v tests/backend/test_ml_and_api.py
```

---

## 4. Local Model Missing (`503 Service Unavailable` or `MODEL OFFLINE`)

**Symptom**: Header shows `MODEL OFFLINE` or `/api/analyze` returns `503`.  
**Fix**: Verify `models/scam_shield_model.joblib` and `models/model_metadata.json` exist. If not, download datasets and train locally:
```bash
python -m backend.ml.datasets --download --prepare
python -m backend.ml.train
```
Then restart Uvicorn (`backend.app.main:app`).

---

## 5. Dataset Download Fails (Offline / Firewall / Rate Limit)

**Symptom**: `download_bttc` or `download_bengali_smishing` prints a network error.  
**Fix**: Download the official dataset file(s) manually in a browser and import offline using the built-in CLI:
```bash
python -m backend.ml.datasets --import-file path/to/BTTC.csv --import-source bttc --prepare
python -m backend.ml.train
```
Valid `--import-source` values: `bttc`, `bengali_smishing`, `uci_sms`.

---

## 6. Frontend Cannot Connect to Backend (`Could not reach the local ML backend`)

**Symptom**: Clicking **Analyze Message** on `http://127.0.0.1:5173` fails.  
**Checklist**:
1. Confirm FastAPI is running on port `8000`: open `http://127.0.0.1:8000/api/health` in your browser.
2. In dev mode (`5173`), Vite proxies `/api` to `http://127.0.0.1:8000` (configured in `frontend/vite.config.ts`). If you changed the backend port, update `proxy['/api'].target`.
3. Alternatively, build the frontend (`npm run build`) and access everything on single-port `http://127.0.0.1:8000`.

---

## 7. Port `8000` or `5173` Already in Use

**Symptom**: `Address already in use` / `EADDRINUSE`.  
**Fix (Windows PowerShell)**:
```powershell
netstat -ano | findstr :8000
# Stop the PID if it's an old uvicorn process, or launch on another port:
.\.venv\Scripts\uvicorn.exe backend.app.main:app --host 127.0.0.1 --port 8010
```

---

## 8. CSV Upload Errors in Batch Scan

- **`Only .csv files are accepted`**: Save Excel `.xlsx` spreadsheets as **CSV UTF-8 (Comma delimited) (.csv)** before uploading.
- **`Uploaded CSV file exceeds the 5 MB size limit`**: Split large exports into files under `5 MB` (up to `500` rows are analyzed per batch).
- **Garbled Bengali characters in Excel after Export**: Bangla Scam Shield writes a UTF-8 BOM (`\uFEFF`) automatically so modern Excel renders Bengali cleanly. If using an older spreadsheet tool, import via *Data → From Text/CSV* and pick **UTF-8**.

---

## 9. Bengali Font Rendering Issues

`Inter` and `Noto Sans Bengali` are bundled locally via `@fontsource/inter` and `@fontsource/noto-sans-bengali` in `frontend/src/main.tsx`. If Bengali text ever falls back to system fonts, run `cd frontend && npm install && npm run build` and hard-refresh the browser (`Ctrl + Shift + R`).
