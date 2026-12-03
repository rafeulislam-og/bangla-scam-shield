# Security Policy — Bangla Scam Shield

**Developed by RAFEUL**

---

## Supported Scope

This security policy covers the **Bangla Scam Shield** local full-stack application (`backend/`, `frontend/`, `models/`, and run scripts).

---

## Built-In Security & Privacy Practices

1. **Zero External AI APIs**: Message classification runs locally in Python via Scikit-learn (`models/scam_shield_model.joblib`). No API keys or third-party inference services are used.
2. **No Raw Message Storage or Logging**: Submitted SMS text and uploaded CSV files are processed strictly in memory and are not written to disk or application logs (`LOG_RAW_MESSAGES = False`).
3. **Offline URL Pattern Inspection Only**: Extracted URLs are inspected strictly via static string/URI parsing (`urllib.parse` + regex). The backend **never** connects to, resolves DNS for, or fetches submitted URLs.
4. **Input Validation & Resource Limits**:
   - Single message length: `2` to `4,000` characters (`Pydantic v2` validation).
   - Batch CSV upload: `.csv` extension enforced, `5 MB` max file size, `500` analyzed rows cap, `5,000` parsed row memory ceiling.
5. **Output & Export Hardening**:
   - Security headers added to API responses (`X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer`).
   - React renders all user text and extracted URLs safely without `dangerouslySetInnerHTML` and without rendering extracted suspicious URLs as clickable hyperlinks.
   - CSV export (`buildBatchExportCsv`) neutralizes leading spreadsheet formula characters (`=`, `+`, `-`, `@`, `\t`, `\r`) to mitigate CSV formula injection.

---

## Honest Security Limitations

- **Automated Risk Triage Only**: Machine learning classifiers and rule engines produce false positives and false negatives. Never treat a `SAFE` label as a 100% safety guarantee.
- **No Live Threat Intelligence**: Offline URL inspection cannot detect newly registered malicious domains that look structurally ordinary, nor can it verify live TLS/reputation status.
- **Remote Hosting Notice**: If deployed on a remote server rather than `127.0.0.1`, submitted messages will traverse the network to that server; configure HTTPS/TLS, restricted CORS origins, and rate limiting before any remote deployment.

---

## Reporting a Vulnerability

If you discover a security bug (such as an XSS vector, CSV injection bypass, path traversal in static serving, or unintended outbound network request):

1. **Do not** open a public issue containing exploit payloads or sensitive user data.
2. Contact the project maintainer (**RAFEUL**) privately through the repository's security advisory channel or direct portfolio contact.
3. Include clear reproduction steps, affected file paths, and expected vs. observed behavior.
