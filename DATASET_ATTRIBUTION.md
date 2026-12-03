# DATASET ATTRIBUTION — BANGLA SCAM SHIELD

Bangla Scam Shield trains exclusively on genuine, publicly licensed labelled datasets. No synthetic training data is fabricated or presented as real data.

---

## 1. BTTC — Bangla Tri-class Text Corpus for Spam, Ham, and Promotional Messages

- **Creators**: Labib Tahmid, Istiak Abedin, Kawsar Ahmed, Zinedin Hassan Chowdhury, Babe Sultana (Green University of Bangladesh, Dhaka, Bangladesh)
- **Official URL**: https://data.mendeley.com/datasets/5wrm959d6f/1
- **DOI**: `10.17632/5wrm959d6f.1`
- **License**: Creative Commons Attribution 4.0 International (**CC BY 4.0**)
- **Raw Records Downloaded**: `10,283` unique Bangla SMS & public Telegram messages (`HAM: 3,904`, `PROMO: 3,695`, `SPAM: 2,684`)
- **Records Used After Cross-Dataset Deduplication**: `10,096` (`train: 7,067`, `validation: 1,514`, `test: 1,515`)
- **Annotation Methodology Note**:
  - `996` messages (`MANUAL`) were independently labelled by 3 annotators (Fleiss' Kappa `0.64`) with a 4th annotator resolving pure disagreements.
  - `9,287` messages (`ANNOTATOR-REVIEWED`) were pseudo-labelled using a logistic regression model trained on the manual seed set and subsequently reviewed and corrected by 3 human annotators (`4.09%` fixed).
  - PII (phone digits, URL paths, email local parts, transaction IDs) was masked with `XXXXX` by the authors.
- **Required Citation**:
  > Tahmid, Labib; Abedin, Istiak; Ahmed, Kawsar; Hassan Chowdhury, Zinedin; Sultana, Babe (2026), “BTTC - A Bangla Tri-class Text Corpus for Spam, Ham, and Promotional Messages”, Mendeley Data, V1, doi: 10.17632/5wrm959d6f.1.

---

## 2. Bengali SMS Smishing Dataset

- **Creator / Publisher**: `shariul-islam` on HuggingFace Hub
- **Official URL**: https://huggingface.co/datasets/shariul-islam/bengali-sms-smishing-dataset
- **License**: **MIT License** (as specified in the dataset card)
- **Raw Records Downloaded**: `7,005` messages across Bengali, English, Banglish, and CodeMix varieties (`normal`, `promo`, `smish`) with official `train` (`4,903`), `validation` (`701`), and `test` (`1,401`) partitions.
- **Records Used After Deduplication**: `6,983` (`train: 4,882`, `validation: 700`, `test: 1,401` — official partitions preserved).
- **Attribution**: Respects the original author's MIT license and official dataset partitions.

---

## 3. UCI SMS Spam Collection (Optional Supplementary English Benchmark)

- **Creators**: Tiago A. Almeida, José María Gómez Hidalgo
- **Official URL**: https://archive.ics.uci.edu/dataset/228/sms
- **License**: Creative Commons Attribution 4.0 International (**CC BY 4.0**)
- **Raw Records Downloaded**: `5,574` English SMS messages (`ham`, `spam`)
- **Records Used**: `2,741` (`train: 1,200` stratified cap, `validation: 770`, `test: 771`).
- **Role**: Supplementary English benchmark. Training contribution was explicitly capped at `1,200` rows (`2,394` rows excluded from training) so English-only SMS never dominate Bangla/Banglish model learning.

---

## Unified Label Mapping

Original labels and source provenance (`source_dataset`, `original_label`, `original_split`, `license`) are preserved in `data/processed/*.parquet`:

| Original Dataset Label | Unified Application Label |
|---|---|
| `HAM` (BTTC, UCI), `normal` (Bengali Smishing) | `SAFE` |
| `PROMO` (BTTC), `promo` (Bengali Smishing) | `PROMOTIONAL` |
| `SPAM` (BTTC, UCI), `smish` (Bengali Smishing) | `SUSPICIOUS` |

---

**Developed by RAFEUL**
