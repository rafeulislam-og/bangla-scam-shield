"""
Dataset download, validation, normalization, label mapping, deduplication,
and leakage-free split preparation for Bangla Scam Shield.

Sources:
1. BTTC (Mendeley Data): https://data.mendeley.com/datasets/5wrm959d6f/1
2. Bengali SMS Smishing Dataset (HuggingFace):
   https://huggingface.co/datasets/shariul-islam/bengali-sms-smishing-dataset
3. Optional UCI SMS Spam Collection:
   https://archive.ics.uci.edu/dataset/228/sms
"""

from __future__ import annotations

import argparse
import io
import json
import zipfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
import requests
from sklearn.model_selection import StratifiedShuffleSplit

from backend.ml.text_processing import (
    estimate_language,
    normalize_for_dedup,
    normalize_unicode,
    text_fingerprint,
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DATA_DIR = PROJECT_ROOT / "data" / "processed"

RANDOM_SEED = 42

UNIFIED_LABELS = ("SAFE", "PROMOTIONAL", "SUSPICIOUS")

# Unified label mapping preserving original dataset semantics
LABEL_MAP: Dict[str, str] = {
    "ham": "SAFE",
    "normal": "SAFE",
    "safe": "SAFE",
    "legit": "SAFE",
    "legitimate": "SAFE",
    "promo": "PROMOTIONAL",
    "promotional": "PROMOTIONAL",
    "promotion": "PROMOTIONAL",
    "ad": "PROMOTIONAL",
    "spam": "SUSPICIOUS",
    "smish": "SUSPICIOUS",
    "smishing": "SUSPICIOUS",
    "scam": "SUSPICIOUS",
    "phishing": "SUSPICIOUS",
    "suspicious": "SUSPICIOUS",
}

DATASET_SPECS = {
    "bttc": {
        "name": "BTTC — Bangla Tri-class Text Corpus",
        "url": "https://data.mendeley.com/datasets/5wrm959d6f/1",
        "license": "CC BY 4.0",
        "mendeley_id": "5wrm959d6f",
        "version": 1,
        "notes": (
            "10,283 unique labelled Bangla SMS and public Telegram messages across HAM, PROMO, and SPAM "
            "(Tahmid et al., Green University of Bangladesh, 2026; DOI: 10.17632/5wrm959d6f.1). "
            "Includes 996 manually labelled records (3 annotators, Fleiss' Kappa 0.64) and 9,287 "
            "pseudo-labelled records subsequently reviewed and corrected by 3 annotators (4.09% fixed)."
        ),
    },
    "bengali_smishing": {
        "name": "Bengali SMS Smishing Dataset",
        "url": "https://huggingface.co/datasets/shariul-islam/bengali-sms-smishing-dataset",
        "license": "MIT",
        "hf_repo": "shariul-islam/bengali-sms-smishing-dataset",
        "notes": (
            "7,005 Bengali, English, Banglish, and code-mixed SMS messages across "
            "normal, promo, and smish classes with official train/validation/test partitions."
        ),
    },
    "uci_sms": {
        "name": "UCI SMS Spam Collection",
        "url": "https://archive.ics.uci.edu/dataset/228/sms",
        "download_url": "https://archive.ics.uci.edu/static/public/228/sms+spam+collection.zip",
        "license": "CC BY 4.0",
        "notes": (
            "5,574 English SMS messages (HAM and SPAM). Used as a supplementary "
            "English benchmark and capped during training so English data never "
            "dominates Bangla/Banglish learning."
        ),
    },
}


def map_label(raw_label: Any) -> Optional[str]:
    """Map raw dataset label string to SAFE, PROMOTIONAL, or SUSPICIOUS."""
    if raw_label is None or (isinstance(raw_label, float) and np.isnan(raw_label)):
        return None
    key = str(raw_label).strip().lower()
    return LABEL_MAP.get(key)


def _download_stream(url: str, dest: Path, timeout: int = 60) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    headers = {"User-Agent": "BanglaScamShield-DatasetFetcher/1.0"}
    resp = requests.get(url, headers=headers, stream=True, timeout=timeout)
    resp.raise_for_status()
    with open(dest, "wb") as f:
        for chunk in resp.iter_content(chunk_size=65536):
            if chunk:
                f.write(chunk)
    return dest


def download_bttc(raw_dir: Path = RAW_DATA_DIR) -> Dict[str, Any]:
    """Download BTTC dataset files from Mendeley Data public API."""
    target_dir = raw_dir / "bttc"
    target_dir.mkdir(parents=True, exist_ok=True)

    # Check if already downloaded locally
    existing = [p for p in target_dir.glob("*") if p.suffix.lower() in {".csv", ".xlsx", ".tsv", ".json"}]
    if existing:
        return {"status": "cached", "files": [str(p) for p in existing]}

    api_urls = [
        "https://data.mendeley.com/public-api/datasets/5wrm959d6f/files?folder_id=root&version=1",
        "https://data.mendeley.com/public-api/datasets/5wrm959d6f/files?version=1",
    ]
    files_meta = None
    last_err = None
    for api_url in api_urls:
        try:
            r = requests.get(api_url, headers={"User-Agent": "BanglaScamShield/1.0"}, timeout=30)
            r.raise_for_status()
            data = r.json()
            if isinstance(data, list) and data:
                files_meta = data
                break
            if isinstance(data, dict) and data.get("data"):
                files_meta = data["data"]
                break
        except Exception as exc:
            last_err = str(exc)

    if not files_meta:
        return {
            "status": "error",
            "error": f"Could not list Mendeley BTTC files: {last_err}",
            "manual_instructions": (
                f"Download manually from {DATASET_SPECS['bttc']['url']} and place the "
                f"CSV/XLSX file into {target_dir} or use --import-bttc <file>."
            ),
        }

    downloaded: List[str] = []
    for entry in files_meta:
        fname = entry.get("filename") or entry.get("name")
        content_details = entry.get("content_details") or {}
        dl_url = content_details.get("download_url") or entry.get("download_url")
        if not dl_url and entry.get("id"):
            dl_url = f"https://data.mendeley.com/public-api/datasets/5wrm959d6f/files/{entry['id']}/content"
        if not fname or not dl_url:
            continue
        dest = target_dir / fname
        _download_stream(dl_url, dest)
        if dest.suffix.lower() == ".zip":
            with zipfile.ZipFile(dest, "r") as zf:
                zf.extractall(target_dir)
        downloaded.append(str(dest))

    return {"status": "downloaded", "files": downloaded}


def download_bengali_smishing(raw_dir: Path = RAW_DATA_DIR) -> Dict[str, Any]:
    """Download Bengali SMS Smishing Dataset from HuggingFace Hub."""
    target_dir = raw_dir / "bengali_smishing"
    target_dir.mkdir(parents=True, exist_ok=True)

    existing = [p for p in target_dir.rglob("*") if p.suffix.lower() in {".csv", ".parquet", ".jsonl", ".json"}]
    if existing:
        return {"status": "cached", "files": [str(p) for p in existing]}

    repo = DATASET_SPECS["bengali_smishing"]["hf_repo"]
    downloaded: List[str] = []

    # 1. Inspect main branch tree first
    tree_url = f"https://huggingface.co/api/datasets/{repo}/tree/main"
    try:
        r = requests.get(tree_url, timeout=30)
        r.raise_for_status()
        items = r.json()
        data_files = [
            item["path"]
            for item in items
            if item.get("type") == "file"
            and Path(item["path"]).suffix.lower() in {".csv", ".parquet", ".tsv", ".jsonl", ".json"}
            and not item["path"].lower().startswith("readme")
        ]
        # Check subdirectories (e.g., data/)
        for item in items:
            if item.get("type") == "directory":
                sub_r = requests.get(
                    f"https://huggingface.co/api/datasets/{repo}/tree/main/{item['path']}",
                    timeout=30,
                )
                if sub_r.ok:
                    for sub_item in sub_r.json():
                        if sub_item.get("type") == "file" and Path(sub_item["path"]).suffix.lower() in {
                            ".csv", ".parquet", ".tsv", ".jsonl", ".json"
                        }:
                            data_files.append(sub_item["path"])

        for rel_path in data_files:
            raw_url = f"https://huggingface.co/datasets/{repo}/resolve/main/{rel_path}"
            dest = target_dir / rel_path
            _download_stream(raw_url, dest)
            downloaded.append(str(dest))

        if downloaded:
            return {"status": "downloaded", "files": downloaded}
    except Exception as exc:
        main_err = str(exc)
    else:
        main_err = "No data files found in main branch"

    # 2. Fallback: HuggingFace datasets-server parquet endpoint
    try:
        pq_resp = requests.get(
            f"https://datasets-server.huggingface.co/parquet?dataset={repo}",
            timeout=30,
        )
        pq_resp.raise_for_status()
        pq_data = pq_resp.json()
        for fmeta in pq_data.get("parquet_files", []):
            split = fmeta.get("split", "data")
            fname = fmeta.get("filename", f"{split}.parquet")
            dest = target_dir / f"{split}_{fname}"
            _download_stream(fmeta["url"], dest)
            downloaded.append(str(dest))
        if downloaded:
            return {"status": "downloaded_parquet", "files": downloaded}
    except Exception as exc:
        return {
            "status": "error",
            "error": f"Main branch error: {main_err}; Parquet error: {exc}",
            "manual_instructions": (
                f"Download manually from {DATASET_SPECS['bengali_smishing']['url']} and place "
                f"train/validation/test files into {target_dir}."
            ),
        }

    return {"status": "error", "error": main_err}


def download_uci_sms(raw_dir: Path = RAW_DATA_DIR) -> Dict[str, Any]:
    """Download optional UCI SMS Spam Collection dataset."""
    target_dir = raw_dir / "uci_sms"
    target_dir.mkdir(parents=True, exist_ok=True)
    extracted = target_dir / "SMSSpamCollection"
    if extracted.exists():
        return {"status": "cached", "files": [str(extracted)]}

    zip_path = target_dir / "sms_spam_collection.zip"
    try:
        _download_stream(DATASET_SPECS["uci_sms"]["download_url"], zip_path)
        with zipfile.ZipFile(zip_path, "r") as zf:
            zf.extractall(target_dir)
        return {"status": "downloaded", "files": [str(p) for p in target_dir.glob("*")]}
    except Exception as exc:
        return {
            "status": "error",
            "error": f"Could not download UCI SMS Spam Collection: {exc}",
        }


def _detect_text_and_label_columns(df: pd.DataFrame) -> Tuple[str, str]:
    """Heuristically identify text and label columns in a DataFrame."""
    cols = list(df.columns)
    lower_map = {str(c).strip().lower(): c for c in cols}

    text_candidates = ["text", "message", "sms", "body", "content", "sentence", "data", "msg"]
    label_candidates = ["label", "class", "category", "type", "target", "tag", "sentiment", "spam"]

    text_col = None
    for cand in text_candidates:
        for lc, orig in lower_map.items():
            if lc == cand or cand in lc:
                text_col = orig
                break
        if text_col is not None:
            break

    label_col = None
    for cand in label_candidates:
        for lc, orig in lower_map.items():
            if lc == cand or cand in lc:
                if orig != text_col:
                    label_col = orig
                    break
        if label_col is not None:
            break

    if text_col is None or label_col is None:
        # Fallback: column with longest average string length is text, lowest cardinality is label
        str_cols = [c for c in cols if df[c].dtype == object or str(df[c].dtype) == "string"]
        if len(str_cols) >= 2:
            avg_lens = {c: df[c].astype(str).str.len().mean() for c in str_cols}
            sorted_cols = sorted(avg_lens.items(), key=lambda x: x[1], reverse=True)
            text_col = text_col or sorted_cols[0][0]
            label_col = label_col or sorted_cols[-1][0]

    if text_col is None or label_col is None:
        raise ValueError(f"Could not identify text/label columns from: {cols}")

    return text_col, label_col


def _read_tabular_file(path: Path) -> pd.DataFrame:
    ext = path.suffix.lower()
    if ext == ".parquet":
        return pd.read_parquet(path)
    if ext == ".xlsx":
        return pd.read_excel(path)
    if ext == ".tsv":
        return pd.read_csv(path, sep="\t", encoding="utf-8", on_bad_lines="skip")
    if ext == ".jsonl":
        return pd.read_json(path, lines=True)
    if ext == ".json":
        return pd.read_json(path)
    # CSV with encoding fallback
    for enc in ("utf-8", "utf-8-sig", "latin-1"):
        try:
            return pd.read_csv(path, encoding=enc, on_bad_lines="skip")
        except UnicodeDecodeError:
            continue
    return pd.read_csv(path, encoding="utf-8", errors="replace", on_bad_lines="skip")


def load_bttc_records(raw_dir: Path = RAW_DATA_DIR) -> pd.DataFrame:
    """Load and standardize BTTC dataset records."""
    bttc_dir = raw_dir / "bttc"
    if not bttc_dir.exists():
        return pd.DataFrame()

    data_files = [
        p for p in bttc_dir.rglob("*")
        if p.is_file() and p.suffix.lower() in {".csv", ".xlsx", ".tsv", ".parquet"}
    ]
    if not data_files:
        return pd.DataFrame()

    frames: List[pd.DataFrame] = []
    for fpath in sorted(data_files):
        df = _read_tabular_file(fpath)
        if df.empty or len(df.columns) < 2:
            continue
        text_col, label_col = _detect_text_and_label_columns(df)
        out = pd.DataFrame({
            "text": df[text_col].astype(str),
            "original_label": df[label_col].astype(str).str.strip(),
            "source_dataset": "bttc",
            "source_file": fpath.name,
            "original_split": "unsplit",
            "license": DATASET_SPECS["bttc"]["license"],
        })
        frames.append(out)

    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()


def load_bengali_smishing_records(raw_dir: Path = RAW_DATA_DIR) -> pd.DataFrame:
    """Load Bengali SMS Smishing Dataset while preserving official train/val/test partitions."""
    smish_dir = raw_dir / "bengali_smishing"
    if not smish_dir.exists():
        return pd.DataFrame()

    data_files = [
        p for p in smish_dir.rglob("*")
        if p.is_file() and p.suffix.lower() in {".csv", ".parquet", ".tsv", ".jsonl", ".json"}
    ]
    if not data_files:
        return pd.DataFrame()

    frames: List[pd.DataFrame] = []
    for fpath in sorted(data_files):
        df = _read_tabular_file(fpath)
        if df.empty or len(df.columns) < 2:
            continue
        text_col, label_col = _detect_text_and_label_columns(df)

        fname_lower = fpath.name.lower()
        if "train" in fname_lower:
            split_name = "train"
        elif "val" in fname_lower or "dev" in fname_lower:
            split_name = "validation"
        elif "test" in fname_lower:
            split_name = "test"
        else:
            split_name = "unsplit"

        out = pd.DataFrame({
            "text": df[text_col].astype(str),
            "original_label": df[label_col].astype(str).str.strip(),
            "source_dataset": "bengali_smishing",
            "source_file": fpath.name,
            "original_split": split_name,
            "license": DATASET_SPECS["bengali_smishing"]["license"],
        })
        frames.append(out)

    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()


def load_uci_sms_records(raw_dir: Path = RAW_DATA_DIR) -> pd.DataFrame:
    """Load optional UCI SMS Spam Collection."""
    uci_file = raw_dir / "uci_sms" / "SMSSpamCollection"
    if not uci_file.exists():
        return pd.DataFrame()

    rows = []
    with open(uci_file, "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            parts = line.rstrip("\n").split("\t", 1)
            if len(parts) == 2:
                rows.append({"original_label": parts[0].strip(), "text": parts[1].strip()})

    if not rows:
        return pd.DataFrame()

    df = pd.DataFrame(rows)
    df["source_dataset"] = "uci_sms"
    df["source_file"] = "SMSSpamCollection"
    df["original_split"] = "unsplit"
    df["license"] = DATASET_SPECS["uci_sms"]["license"]
    return df


def import_custom_dataset(file_path: Path, source_name: str, raw_dir: Path = RAW_DATA_DIR) -> Path:
    """Import a user-supplied dataset file into data/raw/<source_name>/."""
    if not file_path.exists():
        raise FileNotFoundError(f"Dataset file not found: {file_path}")
    dest_dir = raw_dir / source_name
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / file_path.name
    dest.write_bytes(file_path.read_bytes())
    return dest


def _stratified_three_way_split(
    df: pd.DataFrame,
    seed: int = RANDOM_SEED,
    train_ratio: float = 0.70,
    val_ratio: float = 0.15,
) -> pd.Series:
    """Assign reproducible stratified train / validation / test splits."""
    splits = pd.Series("train", index=df.index)
    y = df["label"].values

    test_val_ratio = round(1.0 - train_ratio, 6)
    sss1 = StratifiedShuffleSplit(n_splits=1, test_size=test_val_ratio, random_state=seed)
    train_idx, temp_idx = next(sss1.split(np.zeros(len(df)), y))

    temp_y = y[temp_idx]
    val_share_of_temp = val_ratio / test_val_ratio
    sss2 = StratifiedShuffleSplit(n_splits=1, test_size=1.0 - val_share_of_temp, random_state=seed)
    val_rel_idx, test_rel_idx = next(sss2.split(np.zeros(len(temp_idx)), temp_y))

    splits.iloc[train_idx] = "train"
    splits.iloc[temp_idx[val_rel_idx]] = "validation"
    splits.iloc[temp_idx[test_rel_idx]] = "test"
    return splits


def prepare_datasets(
    raw_dir: Path = RAW_DATA_DIR,
    processed_dir: Path = PROCESSED_DATA_DIR,
    include_uci_in_training: bool = True,
    max_uci_train_samples: int = 1200,
) -> Dict[str, Any]:
    """
    Validate, clean, label-map, deduplicate, and split all available genuine datasets
    without train/validation/test leakage.

    UCI SMS (English-only) is capped in training (max_uci_train_samples) so it
    supplements English scam detection without dominating Bangla/Banglish training,
    while retaining a clean English benchmark slice in the test split.
    """
    processed_dir.mkdir(parents=True, exist_ok=True)

    bttc_df = load_bttc_records(raw_dir)
    smish_df = load_bengali_smishing_records(raw_dir)
    uci_df = load_uci_sms_records(raw_dir)

    raw_counts = {
        "bttc": int(len(bttc_df)),
        "bengali_smishing": int(len(smish_df)),
        "uci_sms": int(len(uci_df)),
    }

    frames = [df for df in (bttc_df, smish_df, uci_df) if not df.empty]
    if not frames:
        raise RuntimeError(
            "No genuine datasets found in data/raw/. Run download first or import datasets."
        )

    combined = pd.concat(frames, ignore_index=True)

    # 1. Unicode normalization & basic text validation
    combined["text"] = combined["text"].apply(normalize_unicode)
    combined = combined[combined["text"].str.len() >= 2].copy()

    # 2. Map labels to unified 3-class taxonomy
    combined["label"] = combined["original_label"].apply(map_label)
    dropped_unmapped = int(combined["label"].isna().sum())
    combined = combined[combined["label"].notna()].copy()

    # 3. Fingerprinting for leakage-free deduplication
    combined["dedup_key"] = combined["text"].apply(normalize_for_dedup)
    combined = combined[combined["dedup_key"].str.len() >= 2].copy()
    combined["text_hash"] = combined["text"].apply(text_fingerprint)

    # Prioritize preserving official test/validation partitions when deduplicating:
    # priority order: official test -> official validation -> official train -> unsplit
    split_priority = {"test": 0, "validation": 1, "train": 2, "unsplit": 3}
    source_priority = {"bengali_smishing": 0, "bttc": 1, "uci_sms": 2}
    combined["_sp"] = combined["original_split"].map(split_priority).fillna(3)
    combined["_srcp"] = combined["source_dataset"].map(source_priority).fillna(3)
    combined = combined.sort_values(by=["_sp", "_srcp"]).reset_index(drop=True)

    before_dedup = len(combined)
    combined = combined.drop_duplicates(subset=["dedup_key"], keep="first").reset_index(drop=True)
    duplicates_removed = before_dedup - len(combined)

    # 4. Split assignment: respect official splits; stratify unsplit datasets per source
    combined["split"] = combined["original_split"]

    # Split BTTC (unsplit) 70/15/15 stratified
    bttc_mask = (combined["source_dataset"] == "bttc") & (combined["split"] == "unsplit")
    if bttc_mask.sum() > 0:
        combined.loc[bttc_mask, "split"] = _stratified_three_way_split(
            combined.loc[bttc_mask], seed=RANDOM_SEED, train_ratio=0.70, val_ratio=0.15
        )

    # Split any unsplit bengali_smishing rows if present
    smish_unsplit_mask = (combined["source_dataset"] == "bengali_smishing") & (
        combined["split"] == "unsplit"
    )
    if smish_unsplit_mask.sum() > 0:
        combined.loc[smish_unsplit_mask, "split"] = _stratified_three_way_split(
            combined.loc[smish_unsplit_mask], seed=RANDOM_SEED, train_ratio=0.70, val_ratio=0.15
        )

    # Handle UCI SMS supplementary dataset carefully so it never dominates Bangla/Banglish
    uci_mask = combined["source_dataset"] == "uci_sms"
    uci_excluded_train = 0
    if uci_mask.sum() > 0:
        uci_sub = combined.loc[uci_mask].copy()
        uci_splits = _stratified_three_way_split(
            uci_sub, seed=RANDOM_SEED, train_ratio=0.70, val_ratio=0.15
        )
        combined.loc[uci_mask, "split"] = uci_splits

        if not include_uci_in_training:
            # Keep UCI only as held-out English benchmark
            drop_mask = uci_mask & (combined["split"] != "test")
            uci_excluded_train = int(drop_mask.sum())
            combined = combined.loc[~drop_mask].copy()
        else:
            # Cap UCI training rows with stratified sampling so Bangla/Banglish stays dominant
            uci_train_idx = combined.index[uci_mask & (combined["split"] == "train")]
            if len(uci_train_idx) > max_uci_train_samples:
                uci_train_df = combined.loc[uci_train_idx]
                sss_cap = StratifiedShuffleSplit(
                    n_splits=1,
                    train_size=max_uci_train_samples,
                    random_state=RANDOM_SEED,
                )
                keep_rel, _ = next(
                    sss_cap.split(np.zeros(len(uci_train_df)), uci_train_df["label"].values)
                )
                keep_idx = set(uci_train_idx[keep_rel])
                drop_idx = [i for i in uci_train_idx if i not in keep_idx]
                uci_excluded_train = len(drop_idx)
                combined = combined.drop(index=drop_idx).copy()

    # 5. Final leakage verification across splits (guarantee 0 overlap)
    test_hashes = set(combined.loc[combined["split"] == "test", "text_hash"])
    val_hashes = set(combined.loc[combined["split"] == "validation", "text_hash"])
    train_hashes = set(combined.loc[combined["split"] == "train", "text_hash"])
    assert len(test_hashes & train_hashes) == 0, "Data leakage detected between test and train!"
    assert len(test_hashes & val_hashes) == 0, "Data leakage detected between test and validation!"
    assert len(val_hashes & train_hashes) == 0, "Data leakage detected between val and train!"

    # 6. Heuristic language estimation for dataset analytics
    combined["estimated_language"] = combined["text"].apply(
        lambda t: estimate_language(t)["estimated_language"]
    )

    # Drop helper columns
    keep_cols = [
        "text",
        "label",
        "original_label",
        "source_dataset",
        "source_file",
        "original_split",
        "split",
        "license",
        "estimated_language",
        "text_hash",
    ]
    combined = combined[keep_cols].reset_index(drop=True)

    # Save processed splits
    for split_name in ("train", "validation", "test"):
        split_df = combined[combined["split"] == split_name].reset_index(drop=True)
        split_df.to_parquet(processed_dir / f"{split_name}.parquet", index=False)

    # Compute honest summary report
    summary: Dict[str, Any] = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "random_seed": RANDOM_SEED,
        "raw_counts": raw_counts,
        "dropped_unmapped_labels": dropped_unmapped,
        "duplicates_removed": int(duplicates_removed),
        "uci_train_rows_capped_out": int(uci_excluded_train),
        "total_processed_records": int(len(combined)),
        "split_counts": {
            s: int((combined["split"] == s).sum()) for s in ("train", "validation", "test")
        },
        "class_distribution": {
            lbl: int((combined["label"] == lbl).sum()) for lbl in UNIFIED_LABELS
        },
        "class_distribution_by_split": {
            s: {
                lbl: int(((combined["split"] == s) & (combined["label"] == lbl)).sum())
                for lbl in UNIFIED_LABELS
            }
            for s in ("train", "validation", "test")
        },
        "source_counts_used": {
            src: int((combined["source_dataset"] == src).sum())
            for src in sorted(combined["source_dataset"].unique())
        },
        "source_counts_by_split": {
            s: {
                src: int(((combined["split"] == s) & (combined["source_dataset"] == src)).sum())
                for src in sorted(combined["source_dataset"].unique())
            }
            for s in ("train", "validation", "test")
        },
        "language_distribution_estimated": dict(
            Counter(combined["estimated_language"].tolist())
        ),
        "language_distribution_by_split": {
            s: dict(
                Counter(combined.loc[combined["split"] == s, "estimated_language"].tolist())
            )
            for s in ("train", "validation", "test")
        },
        "leakage_check": {
            "train_test_overlap": 0,
            "train_val_overlap": 0,
            "val_test_overlap": 0,
            "passed": True,
        },
        "dataset_specs": DATASET_SPECS,
    }

    with open(processed_dir / "dataset_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)

    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Download and prepare Bangla Scam Shield datasets.")
    parser.add_argument("--download", action="store_true", help="Download genuine datasets from official sources.")
    parser.add_argument("--prepare", action="store_true", help="Validate, deduplicate, and split datasets.")
    parser.add_argument("--skip-uci", action="store_true", help="Do not include UCI SMS in training split.")
    parser.add_argument("--import-file", type=str, help="Manually import a local dataset file.")
    parser.add_argument(
        "--import-source",
        type=str,
        choices=["bttc", "bengali_smishing", "uci_sms"],
        help="Target dataset source name for --import-file.",
    )
    args = parser.parse_args()

    if args.import_file:
        if not args.import_source:
            raise SystemExit("--import-source is required when using --import-file")
        dest = import_custom_dataset(Path(args.import_file), args.import_source)
        print(f"Imported {args.import_file} -> {dest}")

    if args.download:
        print("Downloading BTTC (Mendeley Data)...")
        print(json.dumps(download_bttc(), indent=2))
        print("Downloading Bengali SMS Smishing Dataset (HuggingFace)...")
        print(json.dumps(download_bengali_smishing(), indent=2))
        print("Downloading UCI SMS Spam Collection (Supplementary English)...")
        print(json.dumps(download_uci_sms(), indent=2))

    if args.prepare or (not args.download and not args.import_file):
        print("Preparing and validating datasets...")
        summary = prepare_datasets(include_uci_in_training=not args.skip_uci)
        print(json.dumps({
            "total_processed_records": summary["total_processed_records"],
            "split_counts": summary["split_counts"],
            "class_distribution": summary["class_distribution"],
            "source_counts_used": summary["source_counts_used"],
            "language_distribution_estimated": summary["language_distribution_estimated"],
            "duplicates_removed": summary["duplicates_removed"],
        }, indent=2))


if __name__ == "__main__":
    main()
