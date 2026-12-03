# Data Directory — Bangla Scam Shield

This folder stores genuine public datasets downloaded for training and evaluating the local Machine Learning classifier.

## Directory Layout

- `data/raw/` — Original downloaded dataset archives/files (excluded from Git by `.gitignore` so third-party datasets are always fetched directly from their official licensed sources):
  - `data/raw/bttc/` — **BTTC** (Mendeley Data, CC BY 4.0)
  - `data/raw/bengali_smishing/` — **Bengali SMS Smishing Dataset** (HuggingFace, MIT)
  - `data/raw/uci_sms/` — **UCI SMS Spam Collection** (UCI ML Repository, CC BY 4.0)
- `data/processed/` — Cleaned, deduplicated, leakage-free splits:
  - `train.parquet` (`13,149` rows)
  - `validation.parquet` (`2,984` rows)
  - `test.parquet` (`3,687` rows)
  - `dataset_summary.json` (tracked metadata summary with counts, distributions, and `0`-overlap leakage verification)

## Reproducing the Datasets

```bash
python -m backend.ml.datasets --download --prepare
```

To import a manually downloaded dataset offline:

```bash
python -m backend.ml.datasets --import-file path/to/BTTC.csv --import-source bttc --prepare
```

For full source URLs, creators, annotation methodology, and licenses, see [docs/DATASETS_AND_ATTRIBUTION.md](../docs/DATASETS_AND_ATTRIBUTION.md).
