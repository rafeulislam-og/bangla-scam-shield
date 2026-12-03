import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter } from 'react-router-dom';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { AppRoutes } from '../App';
import { buildBatchExportCsv } from '../services/api';
import type { AnalyzeResponse, BatchAnalyzeResponse, BatchPreviewResponse, HealthResponse, ModelMetadata } from '../types/api';

const mockHealth: HealthResponse = {
  status: 'ok',
  model_loaded: true,
  model_name: 'Word + Char TF-IDF Logistic Regression',
  model_version: '1.0.0',
  offline_ready: true,
  external_ai_apis: false,
  raw_message_logging: false,
  metadata_available: true,
};

const mockModelInfo: ModelMetadata = {
  model_key: 'logreg_word_char_tfidf',
  model_name: 'Word + Char TF-IDF Logistic Regression',
  model_version: '1.0.0',
  architecture: 'Word TF-IDF (1,2) + Char_wb TF-IDF (2,5) + Calibrated Logistic Regression',
  feature_engineering: 'Word (1,2) + Char (2,5)',
  calibration_method: 'Sigmoid 5-fold CV',
  trained_at: '2026-12-02T17:00:00Z',
  random_seed: 42,
  classes: ['SAFE', 'PROMOTIONAL', 'SUSPICIOUS'],
  avg_test_inference_ms: 0.42,
  artifact_file: 'scam_shield_model.joblib',
  artifact_size_mb: 3.1,
  supported_languages: ['Bangla', 'Banglish', 'English', 'Mixed'],
  selection_criteria: 'Selected on validation set.',
  dataset_summary: {
    generated_at: '2026-12-02T17:00:00Z',
    random_seed: 42,
    raw_counts: { bttc: 10283, bengali_smishing: 7005, uci_sms: 5574 },
    dropped_unmapped_labels: 0,
    duplicates_removed: 646,
    uci_train_rows_capped_out: 2500,
    total_processed_records: 19820,
    split_counts: { train: 13149, validation: 2984, test: 3687 },
    class_distribution: { SAFE: 8669, PROMOTIONAL: 5366, SUSPICIOUS: 5785 },
    class_distribution_by_split: {},
    source_counts_used: { bttc: 10096, bengali_smishing: 6983, uci_sms: 2741 },
    source_counts_by_split: {},
    language_distribution_estimated: { Bangla: 8108, Mixed: 5887, English: 4665, Banglish: 1160 },
    leakage_check: { train_test_overlap: 0, train_val_overlap: 0, val_test_overlap: 0, passed: true },
    dataset_specs: {
      bttc: { name: 'BTTC', url: 'https://data.mendeley.com/datasets/5wrm959d6f/1', license: 'CC BY 4.0', notes: 'Bangla dataset' },
    },
  },
  validation_comparisons: {
    logreg_word_char_tfidf: {
      model_key: 'logreg_word_char_tfidf',
      display_name: 'Word + Char TF-IDF Logistic Regression',
      architecture: 'TF-IDF + LogReg',
      features: 'Word + Char',
      train_seconds: 5.2,
      selection_score: 0.94,
      validation_metrics: {
        accuracy: 0.94,
        macro_precision: 0.94,
        macro_recall: 0.94,
        macro_f1: 0.94,
        weighted_f1: 0.94,
        per_class: {
          SAFE: { precision: 0.95, recall: 0.95, f1: 0.95, support: 1000 },
          PROMOTIONAL: { precision: 0.93, recall: 0.93, f1: 0.93, support: 900 },
          SUSPICIOUS: { precision: 0.94, recall: 0.94, f1: 0.94, support: 1084 },
        },
        suspicious_precision: 0.94,
        suspicious_recall: 0.94,
        suspicious_f1: 0.94,
        suspicious_false_positive_rate: 0.03,
        suspicious_false_negative_rate: 0.06,
        suspicious_counts: { true_positives: 1020, false_positives: 55, false_negatives: 64, true_negatives: 1845 },
        multiclass_brier_score: 0.09,
        log_loss: 0.18,
        confusion_matrix: { labels: ['SAFE', 'PROMOTIONAL', 'SUSPICIOUS'], matrix: [[950, 25, 25], [30, 840, 30], [34, 30, 1020]] },
      },
    },
  },
  test_metrics: {
    accuracy: 0.941,
    macro_precision: 0.94,
    macro_recall: 0.939,
    macro_f1: 0.9395,
    weighted_f1: 0.941,
    per_class: {
      SAFE: { precision: 0.95, recall: 0.95, f1: 0.95, support: 1500 },
      PROMOTIONAL: { precision: 0.93, recall: 0.92, f1: 0.925, support: 1000 },
      SUSPICIOUS: { precision: 0.94, recall: 0.945, f1: 0.942, support: 1187 },
    },
    suspicious_precision: 0.94,
    suspicious_recall: 0.945,
    suspicious_f1: 0.942,
    suspicious_false_positive_rate: 0.029,
    suspicious_false_negative_rate: 0.055,
    suspicious_counts: { true_positives: 1122, false_positives: 72, false_negatives: 65, true_negatives: 2428 },
    multiclass_brier_score: 0.088,
    log_loss: 0.175,
    confusion_matrix: { labels: ['SAFE', 'PROMOTIONAL', 'SUSPICIOUS'], matrix: [[1425, 35, 40], [48, 920, 32], [35, 30, 1122]] },
  },
  per_source_test_metrics: {
    bttc: { samples: 1515, accuracy: 0.95, macro_f1: 0.95, suspicious_recall: 0.94, suspicious_precision: 0.95 },
  },
  per_language_test_metrics: {
    Bangla: { samples: 1200, accuracy: 0.95, macro_f1: 0.95 },
  },
};

const mockAnalyzeResponse: AnalyzeResponse = {
  prediction: 'SUSPICIOUS',
  display_label: 'SUSPICIOUS / POSSIBLE SCAM',
  summary_headline: 'Potential scam or phishing indicators detected — treat with caution.',
  confidence: 0.962,
  probabilities: { SAFE: 0.021, PROMOTIONAL: 0.017, SUSPICIOUS: 0.962 },
  language_estimate: {
    estimated_language: 'Bangla',
    is_estimate: true,
    note: 'Script estimate: predominantly Bengali script.',
    script_breakdown: { bengali_ratio: 0.92, latin_ratio: 0.08, banglish_cue_count: 0 },
  },
  signals: [
    {
      id: 'CRED_OTP_PIN',
      category: 'CREDENTIAL_REQUEST',
      category_label: 'Credential Request',
      severity: 'high',
      title: 'OTP / PIN / Secret Code Request',
      description: 'Message solicits an OTP or PIN.',
      matched_terms: ['পিন', 'ওটিপি'],
    },
  ],
  warning_signal_count: 1,
  extracted_urls: [
    {
      raw_url: 'http://bkash-kyc-demo.example.invalid/verify',
      domain: 'bkash-kyc-demo.example.invalid',
      scheme: 'http',
      path: '/verify',
      has_query: false,
      is_shortened: false,
      is_raw_ip: false,
      is_punycode: false,
      pattern_risk: 'elevated',
      indicators: [
        {
          code: 'BRAND_LOOKALIKE_DOMAIN',
          severity: 'high',
          label: "Possible 'bkash' lookalike domain",
          detail: 'Does not match official domain.',
        },
      ],
      disclaimer: 'Offline pattern inspection only — live reputation has not been checked.',
    },
  ],
  explanation: 'The local ML model classified this message as SUSPICIOUS (96.2% calibrated confidence).',
  explanation_basis: 'ml_and_signals',
  safety_note: 'Verify independently.',
  recommended_actions: ['Do not click unknown links.', 'Never share OTP or PIN.'],
  disclaimer: 'Automated risk assessment for educational purposes.',
  model_name: 'Word + Char TF-IDF Logistic Regression',
  model_version: '1.0.0',
  processing_stages: {
    text_processing_ms: 0.1,
    language_check_ms: 0.2,
    ml_inference_ms: 1.4,
    signal_evaluation_ms: 0.3,
    total_ms: 2.0,
  },
};

const mockBatchPreview: BatchPreviewResponse = {
  filename: 'test.csv',
  columns: ['id', 'message'],
  suggested_column: 'message',
  total_rows: 2,
  max_batch_rows: 500,
  will_truncate: false,
  preview_rows: [
    { id: '1', message: 'Hello friend' },
    { id: '2', message: 'Send OTP now!' },
  ],
};

const mockBatchAnalyze: BatchAnalyzeResponse = {
  filename: 'test.csv',
  selected_column: 'message',
  total_rows_in_file: 2,
  analyzed_rows: 2,
  skipped_empty_rows: 0,
  truncated_to_limit: false,
  counts: { SAFE: 1, PROMOTIONAL: 0, SUSPICIOUS: 1 },
  average_confidence: 0.93,
  processing_time_ms: 14.2,
  disclaimer: 'Automated risk assessment.',
  results: [
    {
      row_index: 1,
      message_preview: 'Hello friend',
      prediction: 'SAFE',
      confidence: 0.91,
      probabilities: { SAFE: 0.91, PROMOTIONAL: 0.05, SUSPICIOUS: 0.04 },
      estimated_language: 'English',
      warning_signal_count: 0,
      detected_signals: [],
      url_count: 0,
    },
    {
      row_index: 2,
      message_preview: 'Send OTP now!',
      prediction: 'SUSPICIOUS',
      confidence: 0.95,
      probabilities: { SAFE: 0.02, PROMOTIONAL: 0.03, SUSPICIOUS: 0.95 },
      estimated_language: 'English',
      warning_signal_count: 1,
      detected_signals: ['OTP / PIN / Secret Code Request'],
      url_count: 0,
    },
  ],
};

describe('Bangla Scam Shield Frontend', () => {
  beforeEach(() => {
    vi.stubGlobal(
      'fetch',
      vi.fn((input: RequestInfo | URL) => {
        const url = String(input);
        if (url.includes('/api/health')) {
          return Promise.resolve(new Response(JSON.stringify(mockHealth), { status: 200 }));
        }
        if (url.includes('/api/model-info')) {
          return Promise.resolve(new Response(JSON.stringify(mockModelInfo), { status: 200 }));
        }
        if (url.includes('/api/analyze')) {
          return Promise.resolve(new Response(JSON.stringify(mockAnalyzeResponse), { status: 200 }));
        }
        if (url.includes('/api/batch/preview')) {
          return Promise.resolve(new Response(JSON.stringify(mockBatchPreview), { status: 200 }));
        }
        if (url.includes('/api/batch/analyze')) {
          return Promise.resolve(new Response(JSON.stringify(mockBatchAnalyze), { status: 200 }));
        }
        return Promise.resolve(new Response(JSON.stringify({ detail: 'Not found' }), { status: 404 }));
      }),
    );
  });

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it('renders brand identity, tagline, and Developed by RAFEUL in footer', async () => {
    render(
      <MemoryRouter initialEntries={['/']}>
        <AppRoutes />
      </MemoryRouter>,
    );
    expect(screen.getAllByText(/Developed by RAFEUL/i).length).toBeGreaterThan(0);
    expect(screen.getAllByText(/SPOT THE TRAP\. BEFORE YOU TAP\./i).length).toBeGreaterThan(0);
    await waitFor(() => expect(screen.getByText(/LOCAL ML READY/i)).toBeInTheDocument());
  });

  it('validates empty message input, loads demo sample, analyzes, and clears', async () => {
    const user = userEvent.setup();
    render(
      <MemoryRouter initialEntries={['/scan']}>
        <AppRoutes />
      </MemoryRouter>,
    );

    // Empty validation
    await user.click(screen.getByRole('button', { name: /Analyze Message/i }));
    expect(screen.getByRole('alert')).toHaveTextContent(/at least 2 characters/i);

    // Click demo sample chip
    await user.click(screen.getByRole('button', { name: /Suspicious \(Bangla\)/i }));
    const textarea = screen.getByLabelText(/Message text to analyze/i) as HTMLTextAreaElement;
    expect(textarea.value).toContain('বিকাশ');

    // Analyze message
    await user.click(screen.getByRole('button', { name: /Analyze Message/i }));
    await waitFor(() => {
      expect(screen.getAllByText(/SUSPICIOUS \/ POSSIBLE SCAM/i).length).toBeGreaterThanOrEqual(2);
      expect(screen.getAllByText(/96\.2%/).length).toBeGreaterThanOrEqual(2);
      expect(screen.getAllByText(/Offline pattern inspection only/i).length).toBeGreaterThanOrEqual(1);
    });

    // Clear resets textarea and result
    await user.click(screen.getByRole('button', { name: /Clear/i }));
    expect(textarea.value).toBe('');
    expect(screen.getByText(/Ready for Offline Threat Analysis/i)).toBeInTheDocument();
  });

  it('supports CSV upload preview, batch analysis, filtering, and safe CSV export', async () => {
    const user = userEvent.setup();
    render(
      <MemoryRouter initialEntries={['/batch']}>
        <AppRoutes />
      </MemoryRouter>,
    );

    const csvFile = new File(['id,message\n1,Hello friend\n2,Send OTP now!\n'], 'test.csv', {
      type: 'text/csv',
    });
    const fileInput = screen.getByLabelText(/Upload CSV file/i);
    await user.upload(fileInput, csvFile);

    await waitFor(() => {
      expect(screen.getByLabelText(/Message Column/i)).toBeInTheDocument();
    });

    await user.click(screen.getByRole('button', { name: /Analyze Messages/i }));
    await waitFor(() => {
      expect(screen.getByRole('tab', { name: /Suspicious \(1\)/i })).toBeInTheDocument();
      expect(screen.getByText(/OTP \/ PIN \/ Secret Code Request/i)).toBeInTheDocument();
    });

    // Filter suspicious only
    await user.click(screen.getByRole('tab', { name: /Suspicious \(1\)/i }));
    expect(screen.getByText(/OTP \/ PIN \/ Secret Code Request/i)).toBeInTheDocument();
    expect(screen.queryByText(/ML pattern only/i)).not.toBeInTheDocument();

    // CSV export neutralizes formula injection
    const csvOut = buildBatchExportCsv([
      {
        ...mockBatchAnalyze.results[1],
        message_preview: '=CMD|calc',
      },
    ]);
    expect(csvOut).toContain("'=CMD|calc");
  });

  it('navigates across Model Lab, How It Works, and About pages', async () => {
    const user = userEvent.setup();
    render(
      <MemoryRouter initialEntries={['/']}>
        <AppRoutes />
      </MemoryRouter>,
    );

    await user.click(screen.getAllByRole('link', { name: /MODEL LAB/i })[0]);
    await waitFor(() => {
      expect(screen.getByText(/Model Lab & Evaluation/i)).toBeInTheDocument();
      expect(screen.getByText(/Held-Out Test Confusion Matrix/i)).toBeInTheDocument();
    });

    await user.click(screen.getAllByRole('link', { name: /HOW IT WORKS/i })[0]);
    expect(screen.getByText(/01 — INPUT/i)).toBeInTheDocument();
    expect(screen.getByText(/05 — RESULT/i)).toBeInTheDocument();

    await user.click(screen.getAllByRole('link', { name: /ABOUT/i })[0]);
    expect(screen.getByText(/About Bangla Scam Shield/i)).toBeInTheDocument();
    expect(screen.getAllByText(/Developed by RAFEUL/i).length).toBeGreaterThanOrEqual(2);
  });
});
