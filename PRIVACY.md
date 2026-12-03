# PRIVACY & SECURITY POLICY — BANGLA SCAM SHIELD

**Developed by RAFEUL**

---

## 1. Local Processing Architecture

When you run Bangla Scam Shield locally on your own computer:

- Messages entered in the **Message Scanner** or uploaded to the **Batch Scanner** are sent only to your local FastAPI backend (`http://127.0.0.1:8000`).
- Classification runs locally inside Python using the saved Scikit-learn model artifact (`models/scam_shield_model.joblib`).
- **Zero Third-Party AI APIs**: This application does not send messages to OpenAI, Google Gemini, Anthropic Claude, or any external AI inference API. No API keys are used.

---

## 2. Data Storage & Logging Policy

- **No Permanent Message Storage**: Single messages and uploaded CSV files are processed strictly in memory and discarded immediately after the HTTP response is returned.
- **No Raw Message Logging**: Backend logging is restricted to operational lifecycle events (`LOG_RAW_MESSAGES = False`). Request bodies, message contents, and CSV rows are never written to log files or databases.
- **No Analytics Trackers**: The frontend contains zero third-party telemetry, cookies, ad scripts, or tracking beacons. Inter and Noto Sans Bengali fonts are bundled locally via `@fontsource`.

---

## 3. Offline URL Pattern Inspection

- When a message contains links, the URL Inspector parses the string offline using Python's `urllib.parse` and regex pattern rules.
- **No Automatic URL Visits**: The application never fetches, opens, resolves DNS for, or checks external reputation APIs on extracted URLs.
- All URL cards explicitly state: *"Offline pattern inspection only — live reputation has not been checked."*

---

## 4. Input Validation & Export Safety

- Single message input is capped at `4,000` characters.
- Batch CSV uploads are validated to `.csv` files up to `5 MB` and capped at `500` analyzed messages per batch.
- Exported CSV reports neutralize leading spreadsheet formula characters (`=`, `+`, `-`, `@`) to mitigate CSV formula injection when opened in Excel or Google Sheets.

---

## 5. Honest Privacy Limitations

We intentionally avoid exaggerated promises such as *"100% private"* or *"guaranteed scam detection"*:

- **Remote Hosting Caveat**: If this project is deployed on a remote cloud server in the future, messages submitted through the browser will travel over the network to and be processed by that hosting server.
- **Local Machine Security**: Local processing protects against third-party AI data sharing, but overall privacy still depends on the security of the user's browser and operating system.
- **Dataset Download Step**: Internet access is used only during initial setup to install Python/Node dependencies and download the public research datasets (`BTTC`, `Bengali SMS Smishing`, `UCI SMS`). After setup and training, runtime inference works fully offline.
