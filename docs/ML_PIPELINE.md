# Machine Learning Pipeline — Bangla Scam Shield

**Developed by RAFEUL**

This document describes the complete local Machine Learning workflow implemented in `backend/ml/`.

---

## 1. End-to-End Pipeline Stages

```mermaid
flowchart LR
    A[Genuine Public Datasets<br/>BTTC + Bengali Smishing + UCI] --> B[Unicode NFC & Label Mapping<br/>SAFE / PROMOTIONAL / SUSPICIOUS]
    B --> C[SHA-256 Deduplication<br/>646 Duplicates Removed]
    C --> D[Leakage-Free Splits<br/>13,149 Train / 2,984 Val / 3,687 Test]
    D --> E[Bengali-Aware Word 1-2 +<br/>Char 2-5 TF-IDF FeatureUnion]
    E --> F[3 Calibrated Candidate Models<br/>NB / LogReg / LinearSVC]
    F --> G[Validation-Only Selection<br/>Macro F1 + Susp Recall/Prec - FPR]
    G --> H[Single Held-Out Test Eval<br/>95.11% Macro F1 / 95.44% Acc]
    H --> I[Local Artifacts<br/>scam_shield_model.joblib +<br/>model_metadata.json]
```

---

## 2. Dataset Preparation (`backend/ml/datasets.py`)

Run with:
```bash
python -m backend.ml.datasets --download --prepare
```

### Unified Taxonomy
| Original Label | Unified Class |
|---|---|
| `HAM`, `normal` | `SAFE` |
| `PROMO`, `promo` | `PROMOTIONAL` |
| `SPAM`, `smish` | `SUSPICIOUS` |

### Deduplication & Zero-Leakage Guarantee
1. Every text is canonicalized via `normalize_for_dedup` (NFC Unicode, Bengali digits → ASCII digits, lowercase Latin, collapsed whitespace, stripped edge punctuation) and hashed via SHA-256.
2. When duplicates exist across sources, official `test` and `validation` partitions take priority (`test → validation → train → unsplit`), preventing test items from leaking into training.
3. Unsplit corpora (`BTTC` and `UCI SMS`) are partitioned `70% / 15% / 15%` via `StratifiedShuffleSplit(random_state=42)`.
4. **English Dominance Guard**: `UCI SMS` training rows are stratified-capped at `1,200` (`2,394` excess English training rows excluded) so Bangla, Banglish, and code-mixed records represent the majority of training data.
5. Hard `assert` checks verify `0` SHA-256 overlap across `train ∩ test`, `train ∩ validation`, and `validation ∩ test`.

---

## 3. Bengali-Aware Text Preprocessing (`backend/ml/text_processing.py`)

Standard scikit-learn word tokenization (`\b\w\w+\b`) fragments Bengali words because Bengali vowel signs (*kar*: `া`, `ি`, `ী`, `ু`, `ে`, `ো`) and *hasanta* (`্`) have Unicode `Mn`/`Mc` (Mark) categories rather than word (`\w`) categories.

Our preprocessing addresses this directly:
- **Unicode NFC Normalization**: Keeps precomposed Bengali characters consistent and strips zero-width invisible characters.
- **Digit Standardization**: Translates Bengali digits `০-৯` → `0-9`.
- **Entity Placeholders**: Replaces high-cardinality patterns with semantic tokens (`__IP_URL__`, `__URL__`, `__EMAIL__`, `__BD_PHONE__`).
- **Custom Token Pattern**:
  ```python
  BENGALI_SAFE_TOKEN_PATTERN = r"(?:__[A-Z_]+__|[\u0980-\u09FF]+|[a-zA-Z0-9]+(?:['-][a-zA-Z0-9]+)*)"
  ```
  Keeps whole Bengali words intact while preserving Banglish/English words and placeholder markers.

---

## 4. Feature Extraction & Candidate Models (`backend/ml/train.py`)

### Feature Representation
- **Word TF-IDF**: `ngram_range=(1, 2)`, `min_df=2`, `max_df=0.98`, `max_features=45,000`, `sublinear_tf=True` (`40,835` terms learned on train).
- **Character TF-IDF (`char_wb`)**: `ngram_range=(2, 5)`, `min_df=3`, `max_df=0.98`, `max_features=65,000`, `sublinear_tf=True`, weight `0.85` (captures Romanized Banglish spelling variation like *bondho/bondo* and *puruskar/puroshkar*).

### Three Candidate Pipelines (All Probability-Calibrated)
1. **Baseline**: Word TF-IDF `(1,2)` + `CalibratedClassifierCV(MultinomialNB(alpha=0.5), method="sigmoid", cv=5)`
2. **Primary Candidate**: Word + Char `FeatureUnion` + `CalibratedClassifierCV(LogisticRegression(C=2.5, class_weight="balanced", max_iter=1500, solver="lbfgs", random_state=42), method="sigmoid", cv=5)`
3. **Comparison Model**: Word + Char `FeatureUnion` + `CalibratedClassifierCV(LinearSVC(C=0.8, class_weight="balanced", max_iter=3000, random_state=42), method="sigmoid", cv=5)`

---

## 5. Model Selection & Held-Out Evaluation

Selection runs strictly on the `2,984`-sample validation split using:

```text
selection_score = 0.45 * macro_f1
                + 0.30 * suspicious_recall
                + 0.20 * suspicious_precision
                - 0.05 * suspicious_false_positive_rate
```

- **Winner**: **Word + Char TF-IDF Logistic Regression** (`selection_score = 0.8977`, Val Macro F1 `95.22%`, Val Suspicious Recall `93.79%`).
- **Held-Out Test Result (`3,687` unseen samples)**: Accuracy `95.44%`, Macro F1 `95.11%`, Suspicious Recall `94.49%`, Suspicious Precision `95.03%`, Suspicious FPR `1.97%`, Multiclass Brier Score `0.0721`.

Retrain command:
```bash
python -m backend.ml.train
```
