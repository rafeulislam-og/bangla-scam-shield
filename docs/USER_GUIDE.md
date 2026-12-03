# User Guide — Bangla Scam Shield

**SPOT THE TRAP. BEFORE YOU TAP.**  
**Developed by RAFEUL**

A plain-language guide to using Bangla Scam Shield to inspect suspicious SMS, WhatsApp messages, email snippets, and CSV message lists.

---

## 1. Scanning a Single Message

1. Open **http://127.0.0.1:8000** (or `http://127.0.0.1:5173` in dev mode) and click **SCAN MESSAGE** in the top navigation bar.
2. Paste or type any **Bangla**, **Banglish**, **English**, or **Mixed** message into the text box (up to `4,000` characters).
   - You can also click **Paste** to read from your clipboard, or click any **Illustrative Demo Sample** chip to see how the scanner behaves on synthetic examples.
3. Click **Analyze Message** (or press **`Ctrl + Enter`**).
4. Click **Clear** anytime to reset the text box and result panel.

---

## 2. Understanding Your Result

Bangla Scam Shield classifies every message into one of three categories:

- **SAFE / NORMAL** *(Green)*: Resembles ordinary personal, transactional, or informational messages. **Important**: No automated tool can guarantee a message is 100% safe — stay cautious if an unexpected sender asks for money or codes.
- **PROMOTIONAL** *(Amber)*: Resembles telecom packs, commercial discounts, or marketing offers. Always verify the sender before acting on promotions.
- **SUSPICIOUS / POSSIBLE SCAM** *(Crimson Red)*: Resembles scam/phishing messages observed in training data and/or triggered warning signals (such as OTP/PIN requests, account suspension threats, lottery bait, advance fees, or risky URL structures).

### Reading the Details
- **Calibrated Model Confidence & Probability Bars**: Shows the local ML model's estimated likelihood across `SAFE`, `PROMOTIONAL`, and `SUSPICIOUS`.
- **Language (Estimate)**: Automated script/Banglish estimate (helpful context, not perfect language identification).
- **Why this result?**: Explains transparently whether the verdict is supported by matched security rules (`ML + Security Signals`) or came solely from statistical n-gram similarity (`ML Text Patterns`).
- **Detected Security Signals**: Lists matched risk categories with severity tags (`HIGH`, `MEDIUM`, `LOW`, `INFO`) and exact matched terms.
- **Safety Guidance**: Actionable next steps — never share OTP/PIN, never pay advance fees, and verify account alerts inside your official app.

---

## 3. Inspecting Suspicious URL Patterns (Offline)

If a message contains links, the **Offline URL Pattern Inspector** automatically extracts them without ever visiting or opening the website:

- Shows the raw URL (non-clickable for safety), domain, scheme (`http` vs `https`), and whether it is a shortened link, raw IP address, punycode (`xn--`), risky TLD, or possible brand lookalike.
- Always displays: *"Offline pattern inspection only — live reputation has not been checked."*

---

## 4. Scanning Multiple Messages With Batch CSV Scan

1. Click **BATCH SCAN** in the navigation bar.
2. Click **Upload CSV** and choose any `.csv` file (up to `5 MB`; up to `500` messages analyzed per batch).
   - Want to test first? Click **Download Demo CSV** to grab a ready-made multilingual sample CSV.
3. Check the **preview table** and confirm the selected **Message Column** (auto-suggested by default).
4. Click **Analyze Messages**.
5. Use the filter tabs (**All**, **Suspicious**, **Promotional**, **Safe**) or the search box to review flagged rows.
6. Click **Export CSV** to download a Bengali-safe UTF-8 CSV report containing categories, confidence percentages, detected signals, and URL counts.

*Privacy note: Uploaded CSV files are processed strictly in memory and are never saved permanently.*

---

## 5. Exploring the Model Lab

Click **MODEL LAB** to inspect honest, real-time evaluation metrics loaded directly from `models/model_metadata.json`:

- Selected model architecture and local artifact details.
- Held-out test **Macro F1**, **Accuracy**, **Suspicious Recall**, **Suspicious Precision**, **False Positive Rate**, and **Brier Score**.
- Per-class precision/recall/F1 bars and the **Confusion Matrix** heatmap.
- Validation comparison across all three trained models (**Multinomial Naive Bayes**, **Word + Char Logistic Regression**, and **Calibrated Linear SVM**).
- Full dataset attributions, licenses, and split distributions.
