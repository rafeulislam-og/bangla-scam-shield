import type {
  AnalyzeResponse,
  BatchAnalyzeResponse,
  BatchPreviewResponse,
  BatchRowResult,
  HealthResponse,
  ModelMetadata,
} from '../types/api';

const API_BASE = 'https://bangla-scam-shield-api.onrender.com';

async function handleResponse<T>(response: Response): Promise<T> {
  if (!response.ok) {
    let detail = `Request failed with status ${response.status}`;
    try {
      const payload = await response.json();
      if (typeof payload?.detail === 'string') {
        detail = payload.detail;
      } else if (Array.isArray(payload?.detail) && payload.detail[0]?.msg) {
        detail = payload.detail[0].msg;
      }
    } catch {
      // ignore non-json error response
    }
    throw new Error(detail);
  }
  return (await response.json()) as T;
}

export async function fetchHealth(): Promise<HealthResponse> {
  const res = await fetch(`${API_BASE}/api/health`);
  return handleResponse<HealthResponse>(res);
}

export async function fetchModelInfo(): Promise<ModelMetadata> {
  const res = await fetch(`${API_BASE}/api/model-info`);
  return handleResponse<ModelMetadata>(res);
}

export async function analyzeMessage(message: string): Promise<AnalyzeResponse> {
  const res = await fetch(`${API_BASE}/api/analyze`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message }),
  });
  return handleResponse<AnalyzeResponse>(res);
}

export async function previewBatchCsv(file: File): Promise<BatchPreviewResponse> {
  const formData = new FormData();
  formData.append('file', file);
  const res = await fetch(`${API_BASE}/api/batch/preview`, {
    method: 'POST',
    body: formData,
  });
  return handleResponse<BatchPreviewResponse>(res);
}

export async function analyzeBatchCsv(
  file: File,
  column: string,
): Promise<BatchAnalyzeResponse> {
  const formData = new FormData();
  formData.append('file', file);
  formData.append('column', column);
  const res = await fetch(`${API_BASE}/api/batch/analyze`, {
    method: 'POST',
    body: formData,
  });
  return handleResponse<BatchAnalyzeResponse>(res);
}

/**
 * Neutralize spreadsheet formula prefixes (=, +, -, @) and RFC-4180 escape cells.
 */
function sanitizeCsvCell(value: string | number): string {
  let str = String(value ?? '');
  if (/^[=+\-@\t\r]/.test(str)) {
    str = `'${str}`;
  }
  if (/[",\r\n]/.test(str)) {
    str = `"${str.replace(/"/g, '""')}"`;
  }
  return str;
}

export function buildBatchExportCsv(rows: BatchRowResult[]): string {
  const headers = [
    'Row',
    'Prediction',
    'Confidence (%)',
    'SAFE Prob (%)',
    'PROMOTIONAL Prob (%)',
    'SUSPICIOUS Prob (%)',
    'Estimated Language',
    'Warning Signals Count',
    'Detected Signals',
    'URL Count',
    'Message Preview',
  ];

  const lines = [headers.join(',')];
  for (const row of rows) {
    lines.push(
      [
        row.row_index,
        row.prediction,
        (row.confidence * 100).toFixed(1),
        (row.probabilities.SAFE * 100).toFixed(1),
        (row.probabilities.PROMOTIONAL * 100).toFixed(1),
        (row.probabilities.SUSPICIOUS * 100).toFixed(1),
        row.estimated_language,
        row.warning_signal_count,
        row.detected_signals.join(' | '),
        row.url_count,
        row.message_preview,
      ]
        .map(sanitizeCsvCell)
        .join(','),
    );
  }
  // UTF-8 BOM ensures Excel renders Bengali characters cleanly
  return '\uFEFF' + lines.join('\r\n');
}

export function downloadCsvFile(filename: string, csvContent: string): void {
  const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.setAttribute('download', filename);
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  URL.revokeObjectURL(url);
}
