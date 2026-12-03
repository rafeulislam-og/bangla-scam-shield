# Models Directory — Bangla Scam Shield

This folder contains the locally trained, probability-calibrated Scikit-learn model artifact and its genuine held-out evaluation metadata.

## Files

| File | Description |
|---|---|
| `scam_shield_model.joblib` | Serialized Scikit-learn bundle (`10.41 MB`) containing the selected `Word TF-IDF (1,2) + Char_wb TF-IDF (2,5) + 5-fold Sigmoid-Calibrated LogisticRegression` pipeline (`105,835` learned TF-IDF features) and class labels. |
| `model_metadata.json` | Real evaluation output generated directly by `backend/ml/train.py` — validation comparison of all 3 candidate models, held-out test metrics (`95.11%` Macro F1, `95.44%` Accuracy, `94.49%` Suspicious Recall), confusion matrices, per-source/per-language breakdowns, and dataset provenance. |

## Retraining the Model Locally

After preparing datasets (`python -m backend.ml.datasets --download --prepare`):

```bash
python -m backend.ml.train
```

Both `scam_shield_model.joblib` and `model_metadata.json` are regenerated reproducibly with `RANDOM_SEED = 42`. See [docs/MODEL_CARD.md](../docs/MODEL_CARD.md) and [docs/ML_PIPELINE.md](../docs/ML_PIPELINE.md) for full details.
