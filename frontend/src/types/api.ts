export type PredictionLabel = 'SAFE' | 'PROMOTIONAL' | 'SUSPICIOUS';

export interface ScriptBreakdown {
  bengali_ratio: number;
  latin_ratio: number;
  banglish_cue_count: number;
}

export interface LanguageEstimate {
  estimated_language: string;
  is_estimate: boolean;
  note: string;
  script_breakdown: ScriptBreakdown;
}

export interface UrlIndicator {
  code: string;
  severity: 'high' | 'medium' | 'low' | string;
  label: string;
  detail: string;
}

export interface UrlInspectionItem {
  raw_url: string;
  domain: string;
  scheme: string;
  path: string;
  has_query: boolean;
  is_shortened: boolean;
  is_raw_ip: boolean;
  is_punycode: boolean;
  pattern_risk: 'standard' | 'caution' | 'elevated';
  indicators: UrlIndicator[];
  disclaimer: string;
}

export interface SecuritySignal {
  id: string;
  category: string;
  category_label: string;
  severity: 'high' | 'medium' | 'low' | 'info';
  title: string;
  description: string;
  matched_terms: string[];
}

export interface ProcessingStages {
  text_processing_ms: number;
  language_check_ms: number;
  ml_inference_ms: number;
  signal_evaluation_ms: number;
  total_ms: number;
}

export interface AnalyzeResponse {
  prediction: PredictionLabel;
  display_label: string;
  summary_headline: string;
  confidence: number;
  probabilities: Record<PredictionLabel, number>;
  language_estimate: LanguageEstimate;
  signals: SecuritySignal[];
  warning_signal_count: number;
  extracted_urls: UrlInspectionItem[];
  explanation: string;
  explanation_basis: 'ml_and_signals' | 'ml_pattern_only';
  safety_note: string;
  recommended_actions: string[];
  disclaimer: string;
  model_name: string;
  model_version: string;
  processing_stages: ProcessingStages;
}

export interface BatchRowResult {
  row_index: number;
  message_preview: string;
  prediction: PredictionLabel;
  confidence: number;
  probabilities: Record<PredictionLabel, number>;
  estimated_language: string;
  warning_signal_count: number;
  detected_signals: string[];
  url_count: number;
}

export interface BatchPreviewResponse {
  filename: string;
  columns: string[];
  suggested_column: string | null;
  total_rows: number;
  max_batch_rows: number;
  will_truncate: boolean;
  preview_rows: Record<string, string>[];
}

export interface BatchAnalyzeResponse {
  filename: string;
  selected_column: string;
  total_rows_in_file: number;
  analyzed_rows: number;
  skipped_empty_rows: number;
  truncated_to_limit: boolean;
  counts: Record<PredictionLabel, number>;
  average_confidence: number;
  processing_time_ms: number;
  disclaimer: string;
  results: BatchRowResult[];
}

export interface HealthResponse {
  status: string;
  model_loaded: boolean;
  model_name: string | null;
  model_version: string | null;
  offline_ready: boolean;
  external_ai_apis: boolean;
  raw_message_logging: boolean;
  metadata_available: boolean;
  details?: {
    total_processed_records?: number | null;
    macro_f1?: number | null;
  } | null;
}

export interface ClassMetrics {
  precision: number;
  recall: number;
  f1: number;
  support: number;
}

export interface EvaluationMetrics {
  accuracy: number;
  macro_precision: number;
  macro_recall: number;
  macro_f1: number;
  weighted_f1: number;
  per_class: Record<PredictionLabel, ClassMetrics>;
  suspicious_precision: number;
  suspicious_recall: number;
  suspicious_f1: number;
  suspicious_false_positive_rate: number;
  suspicious_false_negative_rate: number;
  suspicious_counts: {
    true_positives: number;
    false_positives: number;
    false_negatives: number;
    true_negatives: number;
  };
  multiclass_brier_score: number;
  log_loss: number;
  confusion_matrix: {
    labels: PredictionLabel[];
    matrix: number[][];
  };
}

export interface CandidateModelInfo {
  model_key: string;
  display_name: string;
  architecture: string;
  features: string;
  train_seconds: number;
  selection_score: number;
  validation_metrics: EvaluationMetrics;
}

export interface DatasetSpec {
  name: string;
  url: string;
  license: string;
  notes: string;
}

export interface ModelMetadata {
  model_key: string;
  model_name: string;
  model_version: string;
  architecture: string;
  feature_engineering: string;
  calibration_method: string;
  trained_at: string;
  random_seed: number;
  classes: PredictionLabel[];
  avg_test_inference_ms: number;
  artifact_file: string;
  artifact_size_mb: number;
  supported_languages: string[];
  selection_criteria: string;
  dataset_summary: {
    generated_at: string;
    random_seed: number;
    raw_counts: Record<string, number>;
    dropped_unmapped_labels: number;
    duplicates_removed: number;
    uci_train_rows_capped_out: number;
    total_processed_records: number;
    split_counts: {
      train: number;
      validation: number;
      test: number;
    };
    class_distribution: Record<PredictionLabel, number>;
    class_distribution_by_split: Record<string, Record<PredictionLabel, number>>;
    source_counts_used: Record<string, number>;
    source_counts_by_split: Record<string, Record<string, number>>;
    language_distribution_estimated: Record<string, number>;
    leakage_check: {
      train_test_overlap: number;
      train_val_overlap: number;
      val_test_overlap: number;
      passed: boolean;
    };
    dataset_specs: Record<string, DatasetSpec>;
  };
  validation_comparisons: Record<string, CandidateModelInfo>;
  test_metrics: EvaluationMetrics;
  per_source_test_metrics: Record<
    string,
    {
      samples: number;
      accuracy: number;
      macro_f1: number;
      suspicious_recall: number;
      suspicious_precision: number;
    }
  >;
  per_language_test_metrics: Record<
    string,
    {
      samples: number;
      accuracy: number;
      macro_f1: number;
    }
  >;
}
