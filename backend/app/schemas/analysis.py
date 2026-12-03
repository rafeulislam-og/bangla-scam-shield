"""Pydantic request and response schemas for Bangla Scam Shield."""

from __future__ import annotations

from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field, field_validator

from backend.app.core.config import MAX_MESSAGE_LENGTH, MIN_MESSAGE_LENGTH

PredictionLabel = Literal["SAFE", "PROMOTIONAL", "SUSPICIOUS"]


class AnalyzeRequest(BaseModel):
    message: str = Field(
        ...,
        min_length=MIN_MESSAGE_LENGTH,
        max_length=MAX_MESSAGE_LENGTH,
        description="SMS, WhatsApp, or email message text to analyze.",
    )

    @field_validator("message")
    @classmethod
    def validate_non_blank(cls, value: str) -> str:
        stripped = value.strip()
        if len(stripped) < MIN_MESSAGE_LENGTH:
            raise ValueError("Please enter a message with at least 2 readable characters.")
        return value


class ScriptBreakdown(BaseModel):
    bengali_ratio: float
    latin_ratio: float
    banglish_cue_count: int


class LanguageEstimate(BaseModel):
    estimated_language: str
    is_estimate: bool = True
    note: str
    script_breakdown: ScriptBreakdown


class UrlIndicator(BaseModel):
    code: str
    severity: str
    label: str
    detail: str


class UrlInspectionItem(BaseModel):
    raw_url: str
    domain: str
    scheme: str
    path: str
    has_query: bool
    is_shortened: bool
    is_raw_ip: bool
    is_punycode: bool
    pattern_risk: Literal["standard", "caution", "elevated"]
    indicators: List[UrlIndicator]
    disclaimer: str


class SecuritySignal(BaseModel):
    id: str
    category: str
    category_label: str
    severity: Literal["high", "medium", "low", "info"]
    title: str
    description: str
    matched_terms: List[str]


class ProcessingStages(BaseModel):
    text_processing_ms: float
    language_check_ms: float
    ml_inference_ms: float
    signal_evaluation_ms: float
    total_ms: float


class AnalyzeResponse(BaseModel):
    prediction: PredictionLabel
    display_label: str
    summary_headline: str
    confidence: float
    probabilities: Dict[PredictionLabel, float]
    language_estimate: LanguageEstimate
    signals: List[SecuritySignal]
    warning_signal_count: int
    extracted_urls: List[UrlInspectionItem]
    explanation: str
    explanation_basis: Literal["ml_and_signals", "ml_pattern_only"]
    safety_note: str
    recommended_actions: List[str]
    disclaimer: str
    model_name: str
    model_version: str
    processing_stages: ProcessingStages


class BatchRowResult(BaseModel):
    row_index: int
    message_preview: str
    prediction: PredictionLabel
    confidence: float
    probabilities: Dict[PredictionLabel, float]
    estimated_language: str
    warning_signal_count: int
    detected_signals: List[str]
    url_count: int


class BatchPreviewResponse(BaseModel):
    filename: str
    columns: List[str]
    suggested_column: Optional[str]
    total_rows: int
    max_batch_rows: int
    will_truncate: bool
    preview_rows: List[Dict[str, str]]


class BatchAnalyzeResponse(BaseModel):
    filename: str
    selected_column: str
    total_rows_in_file: int
    analyzed_rows: int
    skipped_empty_rows: int
    truncated_to_limit: bool
    counts: Dict[PredictionLabel, int]
    average_confidence: float
    processing_time_ms: float
    disclaimer: str
    results: List[BatchRowResult]


class HealthResponse(BaseModel):
    status: str
    model_loaded: bool
    model_name: Optional[str]
    model_version: Optional[str]
    offline_ready: bool
    external_ai_apis: bool = False
    raw_message_logging: bool = False
    metadata_available: bool
    details: Optional[Dict[str, Any]] = None
