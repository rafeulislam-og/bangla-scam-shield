# MODEL CARD — BANGLA SCAM SHIELD (v1.0.0)

**Developed by RAFEUL**

---

## 1. Model Overview

- **Model Name**: Word + Char TF-IDF Logistic Regression (`logreg_word_char_tfidf`)
- **Version**: `1.0.0`
- **Task**: Multi-class SMS / short-message risk classification (`SAFE`, `PROMOTIONAL`, `SUSPICIOUS`)
- **Languages Supported**: Bangla (Bengali script), Banglish (Romanized Bengali), English, and Code-Mixed text
- **Runtime**: 100% local Scikit-learn pipeline (`models/scam_shield_model.joblib`, `10.41 MB`), zero third-party AI APIs
- **Average Local Inference Latency**: `1.789 ms` per message on CPU (measured across 3,687 test samples)

---

## 2. Architecture & Feature Engineering

### Bengali-Aware Preprocessing
1. **Unicode NFC Normalization**: Keeps precomposed Bengali characters consistent and strips zero-width invisible characters.
2. **Digit Standardization**: Maps Bengali digits (`০-৯`) to ASCII (`0-9`) for uniform numeric feature representation while keeping Bengali letters intact.
3. **Entity Tokenization**: Normalizes raw IP links (`__IP_URL__`), URLs (`__URL__`), email addresses (`__EMAIL__`), and Bangladeshi phone numbers (`__BD_PHONE__`).
4. **Bengali-Safe Word Token Pattern**: Standard `\b\w+\b` regex splits Bengali words at every vowel sign (*kar*) and *hasanta* (`Mn`/`Mc` Unicode categories). We use `r"(?:__[A-Z_]+__|[\u0980-\u09FF]+|[a-zA-Z0-9]+(?:['-][a-zA-Z0-9]+)*)"` to keep Bengali words whole.

### Feature Union
- **Word-level TF-IDF**: `ngram_range=(1, 2)`, `min_df=2`, `max_df=0.98`, `max_features=45,000`, `sublinear_tf=True`, weight `1.0`
- **Character-level TF-IDF**: `analyzer="char_wb"`, `ngram_range=(2, 5)`, `min_df=3`, `max_df=0.98`, `max_features=65,000`, `sublinear_tf=True`, weight `0.85` (crucial for Banglish spelling variants such as *bondho/bondo* and *puruskar/puroshkar*)

### Classifier & Probability Calibration
- **Base Estimator**: `LogisticRegression(C=2.5, class_weight="balanced", max_iter=1500, solver="lbfgs", random_state=42)`
- **Calibration**: `CalibratedClassifierCV(method="sigmoid", cv=5)` (Platt scaling via 5-fold cross-validation strictly inside the training split)

---

## 3. Training Data & Leakage Prevention

All training, validation, and testing used **genuine public datasets** (see [DATASET_ATTRIBUTION.md](./DATASET_ATTRIBUTION.md)):

| Split | Records | SAFE | PROMOTIONAL | SUSPICIOUS |
|---|---:|---:|---:|---:|
| **Train** | 13,149 | 5,435 | 3,755 | 3,959 |
| **Validation** | 2,984 | 1,491 | 720 | 773 |
| **Held-Out Test** | 3,687 | 1,743 | 891 | 1,053 |
| **Total Processed** | **19,820** | **8,669** | **5,366** | **5,785** |

- **Deduplication**: `646` exact/normalized duplicate messages were removed before splitting using canonical SHA-256 fingerprints (`normalize_for_dedup`).
- **Official Splits Respected**: The official `train`, `validation`, and `test` partitions of `bengali-sms-smishing-dataset` were preserved.
- **Stratified Splits**: BTTC and UCI SMS were split 70% / 15% / 15% using `StratifiedShuffleSplit(random_state=42)`.
- **English Dominance Guard**: UCI SMS training rows were stratified-capped at `1,200` (`2,394` excess English training rows excluded) so Bangla, Banglish, and code-mixed records dominate training.
- **Leakage Verification**: Verified `0` overlap between `train ∩ test`, `train ∩ validation`, and `validation ∩ test`.

---

## 4. Candidate Model Comparison (Validation Split Only)

Model selection was performed strictly on the **2,984 validation samples** using a composite criterion weighting Macro F1 (45%), Suspicious Recall (30%), Suspicious Precision (20%), minus a 5% penalty on Suspicious False Positive Rate:

| Model | Val Macro F1 | Val Accuracy | Susp. Recall | Susp. Precision | Susp. FPR | Brier Score | Selected |
|---|---:|---:|---:|---:|---:|---:|---|
| Multinomial Naive Bayes (Baseline) | 93.41% | 93.90% | 90.17% | 92.81% | 2.44% | 0.0981 | Benchmark |
| **Word + Char TF-IDF Logistic Regression** | **95.22%** | **95.68%** | **93.79%** | 94.40% | 1.94% | 0.0731 | **Selected** |
| Word + Char TF-IDF Calibrated Linear SVM | 95.20% | 95.64% | 93.01% | **94.85%** | **1.76%** | **0.0670** | Benchmark |

---

## 5. Held-Out Test Set Evaluation (3,687 Unseen Messages)

Evaluated **once** after model selection:

- **Accuracy**: `95.44%`
- **Macro F1**: `95.11%`
- **Macro Precision**: `95.41%`
- **Macro Recall**: `94.84%`
- **Suspicious False Positive Rate**: `1.97%` (`52` false positives out of `2,634` non-suspicious test messages)
- **Suspicious False Negative Rate**: `5.51%` (`58` missed scams out of `1,053` suspicious test messages)
- **Multiclass Brier Score**: `0.0721` (`Log-Loss: 0.1520`)

### Per-Class Held-Out Performance

| Class | Precision | Recall | F1 Score | Support |
|---|---:|---:|---:|---:|
| **SAFE** | 95.61% | 97.53% | 96.56% | 1,743 |
| **PROMOTIONAL** | 95.59% | 92.48% | 94.01% | 891 |
| **SUSPICIOUS** | 95.03% | 94.49% | 94.76% | 1,053 |

### Confusion Matrix (Rows = Actual, Columns = Predicted)

| Actual \ Predicted | SAFE | PROMOTIONAL | SUSPICIOUS |
|---|---:|---:|---:|
| **SAFE** | **1,700** | 20 | 23 |
| **PROMOTIONAL** | 38 | **824** | 29 |
| **SUSPICIOUS** | 40 | 18 | **995** |

### Per-Dataset Held-Out Test Breakdown

| Source Dataset | Test Samples | Accuracy | Macro F1 | Suspicious Recall | Suspicious Precision |
|---|---:|---:|---:|---:|---:|
| `bengali_smishing` (Official Test) | 1,401 | 97.14% | 96.89% | 99.11% | 96.86% |
| `bttc` (Stratified Test) | 1,515 | 92.87% | 92.74% | 90.93% | 92.09% |
| `uci_sms` (English Benchmark) | 771 | 97.41% | 93.62% | 82.11% | 96.30% |

---

## 6. Intended Use & Limitations

### Intended Use
- Educational and informational risk triage for SMS, WhatsApp, and short message snippets in Bangla, Banglish, English, and mixed text.
- Portfolio demonstration of end-to-end local NLP engineering, probability calibration, and explainable warning signals.

### Known Limitations & Misuse Guardrails
- **Not Guaranteed Protection**: False positives (legitimate alerts marked suspicious) and false negatives (novel scams marked safe) will occur. Never rely on this tool as the sole basis for financial decisions.
- **Dataset Drift**: Real-world scammers adapt quickly. BTTC masks PII (`XXXXX`) in its corpus, and UCI SMS reflects older UK/international English SMS patterns (explaining the lower `82.11%` UCI suspicious recall compared to `99.11%` on Bengali SMS Smishing).
- **Offline URL Inspection Only**: Extracted URLs are evaluated purely on string structure without live domain reputation, DNS, or threat-feed queries.
- **Misuse Prohibition**: Do not use this classifier to automatically block critical banking/emergency SMS without human review or to adversarially craft evasive scam templates.
