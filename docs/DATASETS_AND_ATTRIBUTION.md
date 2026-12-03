# Datasets & Attribution — Bangla Scam Shield

**Developed by RAFEUL**

All Machine Learning models in **Bangla Scam Shield** are trained and evaluated exclusively on **genuine, publicly licensed datasets**. No fabricated training messages are generated or presented as real data.

---

## 1. BTTC — Bangla Tri-class Text Corpus for Spam, Ham, and Promotional Messages

- **Creators**: Labib Tahmid, Istiak Abedin, Kawsar Ahmed, Zinedin Hassan Chowdhury, Babe Sultana (Green University of Bangladesh, Dhaka, Bangladesh, March 2026)
- **Official Source URL**: https://data.mendeley.com/datasets/5wrm959d6f/1
- **DOI**: `10.17632/5wrm959d6f.1`
- **License**: Creative Commons Attribution 4.0 International (**CC BY 4.0**)
- **Raw Records Downloaded**: `10,283` unique Bangla SMS and public Telegram messages (`HAM: 3,904`, `PROMO: 3,695`, `SPAM: 2,684`)
- **Records Used After Cross-Dataset Deduplication**: `10,096` (`train: 7,067`, `validation: 1,514`, `test: 1,515`, stratified `70/15/15` with `seed=42`)
- **Documented Annotation Methodology**:
  - `996` messages (`MANUAL`) were independently labelled by 3 annotators (Fleiss' Kappa `0.64`) with a 4th annotator resolving pure disagreements.
  - `9,287` messages (`ANNOTATOR-REVIEWED`) were pseudo-labelled by a logistic regression model trained on the manual seed and subsequently reviewed and corrected by 3 annotators (`4.09%` fixed).
  - PII (last 5 phone digits, URL paths, email local parts, transaction IDs) was masked with `XXXXX` by the authors prior to release.
- **Required Citation**:
  > Tahmid, Labib; Abedin, Istiak; Ahmed, Kawsar; Hassan Chowdhury, Zinedin; Sultana, Babe (2026), “BTTC - A Bangla Tri-class Text Corpus for Spam, Ham, and Promotional Messages”, Mendeley Data, V1, doi: 10.17632/5wrm959d6f.1.

---

## 2. Bengali SMS Smishing Dataset

- **Creator / Publisher**: `shariul-islam` (HuggingFace Hub)
- **Official Source URL**: https://huggingface.co/datasets/shariul-islam/bengali-sms-smishing-dataset
- **License**: **MIT License** (as documented on the HuggingFace dataset card)
- **Raw Records Downloaded**: `7,005` messages covering Bengali, English, Banglish, and CodeMix varieties (`normal`, `promo`, `smish`), published with official `train` (`4,903`), `validation` (`701`), and `test` (`1,401`) partitions.
- **Records Used After Deduplication**: `6,983` (`train: 4,882`, `validation: 700`, `test: 1,401` — official partitions strictly preserved).

---

## 3. UCI SMS Spam Collection (Optional Supplementary English Benchmark)

- **Creators**: Tiago A. Almeida, José María Gómez Hidalgo
- **Official Source URL**: https://archive.ics.uci.edu/dataset/228/sms
- **License**: Creative Commons Attribution 4.0 International (**CC BY 4.0**)
- **Raw Records Downloaded**: `5,574` English SMS messages (`ham`, `spam`)
- **Records Used**: `2,741` (`train: 1,200` stratified cap, `validation: 770`, `test: 771`).
- **Role & Dominance Guard**: Serves as a supplementary English benchmark. `2,394` excess UCI training records were deliberately excluded via stratified subsampling (`seed=42`) so English-only data never dominates Bangla, Banglish, and code-mixed training.

---

## 4. Combined Corpus Statistics (`data/processed/dataset_summary.json`)

| Metric | Value |
|---|---:|
| Combined Raw Records Downloaded | `22,862` |
| Unmapped Labels Dropped | `0` |
| Normalized Duplicates Removed Before Splitting | `646` |
| UCI Training Rows Capped Out | `2,394` |
| **Final Processed Records** | **`19,820`** |
| Train / Validation / Test Counts | `13,149` / `2,984` / `3,687` |
| Class Distribution (`SAFE` / `PROMOTIONAL` / `SUSPICIOUS`) | `8,669` / `5,366` / `5,785` |
| Estimated Language Mix (`Bangla` / `Mixed` / `English` / `Banglish`) | `8,108` / `5,887` / `4,665` / `1,160` |
| Train/Val/Test SHA-256 Overlap | `0` (`passed: true`) |

---

## 5. Unified Label Mapping & Git Licensing Policy

| Original Source Label | Unified Application Label |
|---|---|
| `HAM` (BTTC, UCI), `normal` (Bengali Smishing) | `SAFE` |
| `PROMO` (BTTC), `promo` (Bengali Smishing) | `PROMOTIONAL` |
| `SPAM` (BTTC, UCI), `smish` (Bengali Smishing) | `SUSPICIOUS` |

Original source columns (`source_dataset`, `original_label`, `original_split`, `license`) are retained in `data/processed/*.parquet`. To respect third-party redistribution terms, `data/raw/` and `data/processed/*.parquet` are excluded in `.gitignore` and reproduced locally via `python -m backend.ml.datasets --download --prepare`.
