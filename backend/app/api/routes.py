"""FastAPI endpoints for Bangla Scam Shield."""

from __future__ import annotations

from typing import Any, Dict

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from backend.app.core.config import LOG_RAW_MESSAGES, MAX_CSV_BYTES
from backend.app.schemas.analysis import (
    AnalyzeRequest,
    AnalyzeResponse,
    BatchAnalyzeResponse,
    BatchPreviewResponse,
    HealthResponse,
)
from backend.app.services.batch_service import analyze_csv_batch, preview_csv
from backend.app.services.predictor import predictor

router = APIRouter(prefix="/api", tags=["Bangla Scam Shield"])


def _validate_csv_upload(file: UploadFile) -> str:
    filename = file.filename or "upload.csv"
    if not filename.lower().endswith(".csv"):
        raise HTTPException(
            status_code=400,
            detail="Only .csv files are accepted for batch scanning.",
        )
    return filename


@router.get("/health", response_model=HealthResponse)
def health_check() -> HealthResponse:
    """Return local backend and ML model readiness status."""
    if not predictor.is_loaded:
        predictor.load()
    metadata = predictor.get_metadata()
    return HealthResponse(
        status="ok" if predictor.is_loaded else "model_missing",
        model_loaded=predictor.is_loaded,
        model_name=predictor.model_name,
        model_version=predictor.model_version,
        offline_ready=predictor.is_loaded,
        external_ai_apis=False,
        raw_message_logging=LOG_RAW_MESSAGES,
        metadata_available=metadata is not None,
        details={
            "total_processed_records": metadata.get("dataset_summary", {}).get("total_processed_records")
            if metadata
            else None,
            "macro_f1": metadata.get("test_metrics", {}).get("macro_f1") if metadata else None,
        },
    )


@router.get("/model-info")
def get_model_info() -> Dict[str, Any]:
    """Return real evaluation metrics, dataset provenance, and candidate model comparisons."""
    metadata = predictor.get_metadata()
    if metadata is None:
        raise HTTPException(
            status_code=503,
            detail="Model metadata is not available yet. Please run the training pipeline first.",
        )
    return metadata


@router.post("/analyze", response_model=AnalyzeResponse)
def analyze_message(payload: AnalyzeRequest) -> AnalyzeResponse:
    """Analyze a single message locally using the trained ML classifier and signal engine."""
    try:
        result = predictor.predict_message(payload.message)
        return AnalyzeResponse(**result)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/batch/preview", response_model=BatchPreviewResponse)
async def batch_preview(file: UploadFile = File(...)) -> BatchPreviewResponse:
    """Safely inspect uploaded CSV headers and sample rows in memory."""
    filename = _validate_csv_upload(file)
    raw_bytes = await file.read(MAX_CSV_BYTES + 1)
    if len(raw_bytes) > MAX_CSV_BYTES:
        raise HTTPException(
            status_code=413,
            detail="Uploaded CSV file exceeds the 5 MB size limit.",
        )
    try:
        result = preview_csv(filename=filename, raw_bytes=raw_bytes)
        return BatchPreviewResponse(**result)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/batch/analyze", response_model=BatchAnalyzeResponse)
async def batch_analyze(
    file: UploadFile = File(...),
    column: str = Form(...),
) -> BatchAnalyzeResponse:
    """Analyze up to 500 messages from an uploaded CSV in memory without saving messages."""
    filename = _validate_csv_upload(file)
    raw_bytes = await file.read(MAX_CSV_BYTES + 1)
    if len(raw_bytes) > MAX_CSV_BYTES:
        raise HTTPException(
            status_code=413,
            detail="Uploaded CSV file exceeds the 5 MB size limit.",
        )
    try:
        result = analyze_csv_batch(
            filename=filename,
            raw_bytes=raw_bytes,
            column_name=column.strip(),
            model_predictor=predictor,
        )
        return BatchAnalyzeResponse(**result)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
