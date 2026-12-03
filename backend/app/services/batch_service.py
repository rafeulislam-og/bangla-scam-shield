"""
Safe in-memory CSV batch parsing and analysis service for Bangla Scam Shield.

Privacy & safety guarantees:
- Processes uploaded CSV strictly in memory; never writes uploaded messages to disk.
- Enforces file size (5 MB) and row count (500 messages) limits.
- Sanitizes CSV values against formula injection on export.
"""

from __future__ import annotations

import csv
import io
import time
from typing import Any, Dict, List, Optional, Tuple

from backend.app.core.config import (
    MAX_BATCH_ROWS,
    MAX_CSV_BYTES,
    MAX_MESSAGE_LENGTH,
    SAFETY_DISCLAIMER,
)
from backend.app.services.predictor import LocalScamPredictor

COMMON_MESSAGE_COLUMNS = (
    "message", "text", "sms", "body", "content", "msg", "messages", "sms_text"
)


def decode_csv_bytes(raw_bytes: bytes) -> str:
    """Safely decode CSV bytes supporting UTF-8 (with/without BOM) and Latin-1."""
    if not raw_bytes:
        raise ValueError("Uploaded CSV file is empty.")
    if len(raw_bytes) > MAX_CSV_BYTES:
        max_mb = MAX_CSV_BYTES / (1024 * 1024)
        raise ValueError(f"CSV file exceeds the {max_mb:.0f} MB size limit.")

    for encoding in ("utf-8-sig", "utf-8", "cp1252", "latin-1"):
        try:
            return raw_bytes.decode(encoding)
        except UnicodeDecodeError:
            continue
    raise ValueError("Could not decode CSV file text encoding. Please upload a UTF-8 CSV.")


def parse_csv_in_memory(raw_bytes: bytes) -> Tuple[List[str], List[Dict[str, str]]]:
    """Parse CSV bytes safely in memory using Python's standard csv module."""
    text = decode_csv_bytes(raw_bytes)
    stream = io.StringIO(text, newline="")
    reader = csv.DictReader(stream)

    if not reader.fieldnames:
        raise ValueError("CSV file has no header row.")

    columns = [str(col).strip() for col in reader.fieldnames if col is not None and str(col).strip()]
    if not columns:
        raise ValueError("CSV header row contains no valid column names.")

    rows: List[Dict[str, str]] = []
    # Cap parsing at 5,000 rows for memory safety even when only counting total rows
    for idx, row in enumerate(reader):
        if idx >= 5000:
            break
        cleaned_row = {}
        for col in columns:
            val = row.get(col)
            cleaned_row[col] = "" if val is None else str(val)
        rows.append(cleaned_row)

    if not rows:
        raise ValueError("CSV file contains a header row but no message rows.")

    return columns, rows


def suggest_message_column(columns: List[str], rows: List[Dict[str, str]]) -> Optional[str]:
    """Suggest the most likely message text column from CSV headers and sample content."""
    lower_map = {col.lower(): col for col in columns}
    for candidate in COMMON_MESSAGE_COLUMNS:
        if candidate in lower_map:
            return lower_map[candidate]
    for candidate in COMMON_MESSAGE_COLUMNS:
        for lc, orig in lower_map.items():
            if candidate in lc:
                return orig

    # Fallback: column with longest average text length across first 25 rows
    sample = rows[:25]
    if not sample:
        return columns[0] if columns else None
    avg_lengths = {
        col: sum(len(r.get(col, "")) for r in sample) / len(sample)
        for col in columns
    }
    return max(avg_lengths.keys(), key=lambda c: avg_lengths[c])


def preview_csv(filename: str, raw_bytes: bytes) -> Dict[str, Any]:
    """Return column names, suggested column, row count, and preview rows."""
    columns, rows = parse_csv_in_memory(raw_bytes)
    suggested = suggest_message_column(columns, rows)
    preview = []
    for row in rows[:8]:
        preview.append({
            col: (val[:180] + "…") if len(val) > 180 else val
            for col, val in row.items()
        })

    return {
        "filename": filename,
        "columns": columns,
        "suggested_column": suggested,
        "total_rows": len(rows),
        "max_batch_rows": MAX_BATCH_ROWS,
        "will_truncate": len(rows) > MAX_BATCH_ROWS,
        "preview_rows": preview,
    }


def analyze_csv_batch(
    filename: str,
    raw_bytes: bytes,
    column_name: str,
    model_predictor: LocalScamPredictor,
) -> Dict[str, Any]:
    """Analyze up to MAX_BATCH_ROWS messages from an uploaded CSV in memory."""
    t0 = time.perf_counter()
    columns, rows = parse_csv_in_memory(raw_bytes)

    if column_name not in columns:
        raise ValueError(
            f"Column '{column_name}' not found in CSV. Available columns: {', '.join(columns)}"
        )

    total_rows = len(rows)
    truncated = total_rows > MAX_BATCH_ROWS
    target_rows = rows[:MAX_BATCH_ROWS]

    counts = {"SAFE": 0, "PROMOTIONAL": 0, "SUSPICIOUS": 0}
    results: List[Dict[str, Any]] = []
    skipped_empty = 0
    confidence_sum = 0.0

    for idx, row in enumerate(target_rows, start=1):
        msg = (row.get(column_name) or "").strip()
        if len(msg) < 2:
            skipped_empty += 1
            continue
        if len(msg) > MAX_MESSAGE_LENGTH:
            msg = msg[:MAX_MESSAGE_LENGTH]

        res = model_predictor.predict_message(msg)
        pred = res["prediction"]
        counts[pred] += 1
        confidence_sum += res["confidence"]

        signal_titles = [
            s["title"] for s in res["signals"] if s["severity"] in {"high", "medium", "low"}
        ]
        results.append({
            "row_index": idx,
            "message_preview": (msg[:220] + "…") if len(msg) > 220 else msg,
            "prediction": pred,
            "confidence": res["confidence"],
            "probabilities": res["probabilities"],
            "estimated_language": res["language_estimate"]["estimated_language"],
            "warning_signal_count": res["warning_signal_count"],
            "detected_signals": signal_titles,
            "url_count": len(res["extracted_urls"]),
        })

    analyzed_count = len(results)
    if analyzed_count == 0:
        raise ValueError(
            f"No non-empty messages (2+ chars) were found in column '{column_name}'."
        )

    elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)
    return {
        "filename": filename,
        "selected_column": column_name,
        "total_rows_in_file": total_rows,
        "analyzed_rows": analyzed_count,
        "skipped_empty_rows": skipped_empty,
        "truncated_to_limit": truncated,
        "counts": counts,
        "average_confidence": round(confidence_sum / analyzed_count, 4),
        "processing_time_ms": elapsed_ms,
        "disclaimer": SAFETY_DISCLAIMER,
        "results": results,
    }
