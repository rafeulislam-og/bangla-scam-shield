# API Reference — Bangla Scam Shield

**Base URL (Local Default)**: `http://127.0.0.1:8000`  
**Interactive OpenAPI Docs (when running)**: `http://127.0.0.1:8000/docs`  
**Authentication**: None required (100% local runtime; zero API keys).

---

## 1. `GET /api/health`

Returns local backend health, model readiness, and privacy invariants.

### Response (`200 OK`)
```json
{
  "status": "ok",
  "model_loaded": true,
  "model_name": "Word + Char TF-IDF Logistic Regression",
  "model_version": "1.0.0",
  "offline_ready": true,
  "external_ai_apis": false,
  "raw_message_logging": false,
  "metadata_available": true,
  "details": {
    "total_processed_records": 19820,
    "macro_f1": 0.9511
  }
}
```

---

## 2. `GET /api/model-info`

Returns the complete evaluation and dataset provenance JSON stored in `models/model_metadata.json` (used directly by the **Model Lab** page).

### Response (`200 OK`)
Includes:
- `model_key`, `model_name`, `model_version`, `architecture`, `feature_engineering`, `calibration_method`, `trained_at`, `avg_test_inference_ms`, `artifact_size_mb`
- `dataset_summary` (raw counts, deduplication stats, split counts, class distribution, language estimates, `leakage_check`, `dataset_specs`)
- `validation_comparisons` (full validation metrics and confusion matrices for all 3 candidate models)
- `test_metrics` (held-out test accuracy, macro F1, per-class metrics, confusion matrix, FPR/FNR, Brier score, log-loss)
- `per_source_test_metrics` & `per_language_test_metrics`

### Possible Errors
- `503 Service Unavailable`: `models/model_metadata.json` does not exist yet (run `python -m backend.ml.train`).

---

## 3. `POST /api/analyze`

Classifies a single Bangla, Banglish, English, or code-mixed message using the local calibrated ML model, supplementary security signal engine, and offline URL pattern inspector.

### Request Body (`application/json`)
| Field | Type | Validation | Description |
|---|---|---|---|
| `message` | `string` | Required, `2`–`4,000` chars (non-blank after strip) | SMS, WhatsApp, or email message text |

```json
{
  "message": "সতর্কতা: আপনার নগদ ওয়ালেট সাময়িকভাবে স্থগিত করা হয়েছে। ২৪ ঘণ্টার মধ্যে কেওয়াইসি আপডেট করতে আপনার পিন ও ওটিপি দিন: http://nagad-kyc-alert.top/update"
}
```

### Response (`200 OK`)
```json
{
  "prediction": "SUSPICIOUS",
  "display_label": "SUSPICIOUS / POSSIBLE SCAM",
  "summary_headline": "Potential scam or phishing indicators detected — treat with caution.",
  "confidence": 0.9656,
  "probabilities": {
    "SAFE": 0.0106,
    "PROMOTIONAL": 0.0237,
    "SUSPICIOUS": 0.9656
  },
  "language_estimate": {
    "estimated_language": "Bangla",
    "is_estimate": true,
    "note": "Script estimate: predominantly Bengali script.",
    "script_breakdown": {
      "bengali_ratio": 1.0,
      "latin_ratio": 0.0,
      "banglish_cue_count": 0
    }
  },
  "signals": [
    {
      "id": "CRED_OTP_PIN",
      "category": "CREDENTIAL_REQUEST",
      "category_label": "Credential Request",
      "severity": "high",
      "title": "OTP / PIN / Secret Code Request",
      "description": "Message references or solicits a one-time password (OTP), PIN, or confidential security code.",
      "matched_terms": ["পিন", "ওটিপি"]
    }
  ],
  "warning_signal_count": 9,
  "extracted_urls": [
    {
      "raw_url": "http://nagad-kyc-alert.top/update",
      "domain": "nagad-kyc-alert.top",
      "scheme": "http",
      "path": "/update",
      "has_query": false,
      "is_shortened": false,
      "is_raw_ip": false,
      "is_punycode": false,
      "pattern_risk": "elevated",
      "indicators": [
        {
          "code": "BRAND_LOOKALIKE_DOMAIN",
          "severity": "high",
          "label": "Possible 'nagad' lookalike domain",
          "detail": "Domain mentions 'nagad' but does not match official domain(s) (nagad.com.bd)."
        }
      ],
      "disclaimer": "Offline pattern inspection only — live reputation has not been checked."
    }
  ],
  "explanation": "The local ML model classified this message as SUSPICIOUS (96.6% calibrated confidence), and the supplementary signal engine flagged 9 warning signal(s): ...",
  "explanation_basis": "ml_and_signals",
  "safety_note": "This message resembles scam or phishing patterns observed in training data and/or triggered security warning signals. Do not act on it without independent verification.",
  "recommended_actions": [
    "Do not click unknown or shortened links in this message.",
    "Never share OTP, PIN, password, CVV, or NID information with anyone."
  ],
  "disclaimer": "This tool provides an automated risk assessment for educational and informational purposes. It can produce false positives and false negatives. Always verify suspicious communication through official channels.",
  "model_name": "Word + Char TF-IDF Logistic Regression",
  "model_version": "1.0.0",
  "processing_stages": {
    "text_processing_ms": 0.08,
    "language_check_ms": 0.14,
    "ml_inference_ms": 5.52,
    "signal_evaluation_ms": 0.42,
    "total_ms": 6.16
  }
}
```

### Possible Errors
- `422 Unprocessable Entity`: Blank message, shorter than `2` characters, or longer than `4,000` characters.
- `503 Service Unavailable`: Trained model artifact (`models/scam_shield_model.joblib`) missing.

---

## 4. `POST /api/batch/preview`

Safely parses an uploaded `.csv` file in memory, returns header columns, suggests the message column, and previews up to the first `8` rows without storing anything to disk.

### Request (`multipart/form-data`)
- `file`: `.csv` file (max `5 MB`)

### Response (`200 OK`)
```json
{
  "filename": "sample_messages.csv",
  "columns": ["id", "sender", "message"],
  "suggested_column": "message",
  "total_rows": 6,
  "max_batch_rows": 500,
  "will_truncate": false,
  "preview_rows": [
    { "id": "1", "sender": "friend", "message": "ভাই, আজ বিকেলে ৫টার দিকে..." }
  ]
}
```

### Possible Errors
- `400 Bad Request`: File does not end with `.csv`, file is empty, missing header row, or contains no data rows.
- `413 Content Too Large`: File exceeds `5 MB`.

---

## 5. `POST /api/batch/analyze`

Analyzes up to `500` rows from an uploaded `.csv` file in memory using the chosen column name.

### Request (`multipart/form-data`)
- `file`: `.csv` file (max `5 MB`)
- `column`: Form string matching an existing CSV column header

### Response (`200 OK`)
```json
{
  "filename": "sample_messages.csv",
  "selected_column": "message",
  "total_rows_in_file": 6,
  "analyzed_rows": 6,
  "skipped_empty_rows": 0,
  "truncated_to_limit": false,
  "counts": { "SAFE": 2, "PROMOTIONAL": 1, "SUSPICIOUS": 3 },
  "average_confidence": 0.96,
  "processing_time_ms": 145.0,
  "disclaimer": "This tool provides an automated risk assessment...",
  "results": [
    {
      "row_index": 4,
      "message_preview": "জরুরি সতর্কতা! আপনার বিকাশ একাউন্ট বন্ধ হয়ে যাবে...",
      "prediction": "SUSPICIOUS",
      "confidence": 0.963,
      "probabilities": { "SAFE": 0.014, "PROMOTIONAL": 0.023, "SUSPICIOUS": 0.963 },
      "estimated_language": "Bangla",
      "warning_signal_count": 8,
      "detected_signals": ["OTP / PIN / Secret Code Request", "Account Suspension or Closure Threat"],
      "url_count": 1
    }
  ]
}
```

### Possible Errors
- `400 Bad Request`: Non-CSV filename, invalid/missing `column` name, or no non-empty messages (`2+` chars) in the chosen column.
- `413 Content Too Large`: File exceeds `5 MB`.
- `503 Service Unavailable`: Local model artifact missing.
