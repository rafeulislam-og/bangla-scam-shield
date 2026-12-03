# Model Card — Bangla Scam Shield (v1.0.0)

**Developed by RAFEUL**

---

## 1. Model Details

- **Model Name**: Word + Char TF-IDF Logistic Regression (`logreg_word_char_tfidf`)
- **Version**: `1.0.0`
- **Algorithm**: `FeatureUnion(Word TF-IDF (1,2), Char_wb TF-IDF (2,5))` → `CalibratedClassifierCV(LogisticRegression(C=2.5, class_weight="balanced"), method="sigmoid", cv=5)`
- **Trained Artifact**: `models/scam_shield_model.joblib` (`10.41 MB`, `105,835` learned TF-IDF features)
- **Random Seed**: `42`
- **Training Timestamp**: `2026-12-02T17:18:13Z`
- **Average Local CPU Inference Latency**: `1.789 ms/message` (measured over `3,687` held-out test messages)
- **External AI APIs**: None (`0`)

---

## 2. Intended Use

- **Primary Use**: Educational and informational automated risk triage for Bangla, Banglish, English, and code-mixed SMS, WhatsApp messages, and short email snippets across three classes: `SAFE`, `PROMOTIONAL`, and `SUSPICIOUS`.
- **Out-of-Scope / Misuse**:
  - Must **not** be deployed as an autonomous zero-human-review blocker for critical banking, government, or medical alerts.
  - Must **not** be presented as guaranteed scam detection (`100%` safe or `100%` accurate).
  - Must **not** be used to adversarially optimize evasive phishing messages.

---

## 3. Training & Evaluation Data

Trained and evaluated exclusively on genuine public corpora (`19,820` deduplicated records; `0` train/val/test overlap):

| Split | Total | SAFE | PROMOTIONAL | SUSPICIOUS |
|---|---:|---:|---:|---:|
| **Train** | 13,149 | 5,435 | 3,755 | 3,959 |
| **Validation** | 2,984 | 1,491 | 720 | 773 |
| **Held-Out Test** | 3,687 | 1,743 | 891 | 1,053 |

Sources: **BTTC** (`10,096` used), **Bengali SMS Smishing Dataset** (`6,983` used, official splits preserved), and capped **UCI SMS Spam Collection** (`2,741` used; training capped at `1,200`). See [DATASETS_AND_ATTRIBUTION.md](./DATASETS_AND_ATTRIBUTION.md).

---

## 4. Actual Evaluation Metrics

### Candidate Model Comparison (Validation Split: `2,984` samples)

| Candidate Model | Val Accuracy | Val Macro F1 | Susp. Recall | Susp. Precision | Susp. FPR | Brier Score | Selected |
|---|---:|---:|---:|---:|---:|---:|---|
| Multinomial Naive Bayes (Baseline) | 93.90% | 93.41% | 90.17% | 92.81% | 2.44% | 0.0981 | No |
| **Word + Char TF-IDF Logistic Regression** | **95.68%** | **95.22%** | **93.79%** | 94.40% | 1.94% | 0.0731 | **Yes** |
| Word + Char TF-IDF Calibrated Linear SVM | 95.64% | 95.20% | 93.01% | **94.85%** | **1.76%** | **0.0670** | No |

### Selected Model — Held-Out Test Split (`3,687` unseen samples)

- **Accuracy**: `95.44%` | **Macro F1**: `95.11%` | **Macro Precision**: `95.41%` | **Macro Recall**: `94.84%`
- **Suspicious FPR**: `1.97%` (`52` FP / `2,634` non-scam) | **Suspicious FNR**: `5.51%` (`58` FN / `1,053` scam)
- **Multiclass Brier Score**: `0.0721` | **Log-Loss**: `0.1520`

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

### Per-Source Held-Out Test Breakdown

| Dataset Source | Test Samples | Accuracy | Macro F1 | Suspicious Recall | Suspicious Precision |
|---|---:|---:|---:|---:|---:|
| `bengali_smishing` | 1,401 | 97.14% | 96.89% | 99.11% | 96.86% |
| `bttc` | 1,515 | 92.87% | 92.74% | 90.93% | 92.09% |
| `uci_sms` | 771 | 97.41% | 93.62% | 82.11% | 96.30% |

---

## 5. Known Limitations, Biases & Error Characteristics

1. **False Positive Patterns (`52` test FPs)**: Predominantly occur on `PROMOTIONAL` (`29`) and transactional `SAFE` (`23`) messages that share vocabulary with scams (e.g., short URL links, account debit notifications, or bold bonus phrasing).
2. **False Negative Patterns (`58` test FNs)**: Concentrated in `bttc` (`36`) and older UK-style English `uci_sms` (`17`, where training rows were capped at `1,200` to preserve Bangla/Banglish priority).
3. **Masking Artifacts**: BTTC masks PII (`XXXXX`) in its source texts, which differs slightly from unmasked real-world messages (mitigated via entity placeholder tokens `__BD_PHONE__`, `__URL__`, `__EMAIL__`).
4. **Pseudo-Label Noise**: `9,287` of `10,283` BTTC rows were pseudo-labelled then human-reviewed (`4.09%` fixed by 3 annotators), so minor annotation ambiguity between aggressive `PROMO` and `SPAM` exists in the ground truth itself.
5. **No Contextual Sender Metadata**: Because the classifier sees only message text (not carrier sender IDs or DKIM headers), identical wording from an official bank vs. an impersonator produces the same ML score. Always verify through official apps.
