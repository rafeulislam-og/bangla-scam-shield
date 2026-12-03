import React, { useMemo, useRef, useState } from 'react';
import {
  AlertTriangleIcon,
  DownloadIcon,
  InfoCircleIcon,
  ScanIcon,
  UploadCsvIcon,
} from '../components/Icons';
import {
  analyzeBatchCsv,
  buildBatchExportCsv,
  downloadCsvFile,
  previewBatchCsv,
} from '../services/api';
import type {
  BatchAnalyzeResponse,
  BatchPreviewResponse,
  PredictionLabel,
} from '../types/api';
import styles from './BatchScanPage.module.css';

type FilterMode = 'ALL' | PredictionLabel;

const SAMPLE_DEMO_CSV =
  '\uFEFFid,sender_type,message\r\n' +
  '1,personal,"ভাই, কালকে সকাল ১০টায় ক্লাস আছে, সময়মতো চলে এসো।"\r\n' +
  '2,personal,"Bhai ami rastay achi, 15 minute por call dicchi."\r\n' +
  '3,telecom,"বিশেষ অফার! মাত্র ৭৯ টাকায় ৩ জিবি ইন্টারনেট ৭ দিন। ডায়াল করুন *000*1#।"\r\n' +
  '4,alert,"জরুরি: আপনার বিকাশ একাউন্ট বন্ধ হয়ে যাবে! এখনই পিন ও ওটিপি দিন: http://bkash-demo.example.invalid/kyc"\r\n' +
  '5,unknown,"Congratulations! Apni 1,00,000 taka lottery jitechen. Claim korte 500 tk fee send money korun."\r\n' +
  '6,alert,"URGENT: Your bank account is suspended. Verify PIN and OTP immediately at http://198.51.100.12/login"\r\n';

export const BatchScanPage: React.FC = () => {
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [preview, setPreview] = useState<BatchPreviewResponse | null>(null);
  const [selectedColumn, setSelectedColumn] = useState<string>('');
  const [analysis, setAnalysis] = useState<BatchAnalyzeResponse | null>(null);
  const [filter, setFilter] = useState<FilterMode>('ALL');
  const [searchQuery, setSearchQuery] = useState('');
  const [loadingPreview, setLoadingPreview] = useState(false);
  const [loadingAnalyze, setLoadingAnalyze] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement | null>(null);

  const handleFileSelected = async (file: File | null) => {
    if (!file) return;
    setError(null);
    setAnalysis(null);
    setPreview(null);

    if (!file.name.toLowerCase().endsWith('.csv')) {
      setError('Please select a valid .csv file.');
      return;
    }
    if (file.size > 5 * 1024 * 1024) {
      setError('CSV file exceeds the 5 MB safety limit.');
      return;
    }

    setSelectedFile(file);
    setLoadingPreview(true);
    try {
      const prev = await previewBatchCsv(file);
      setPreview(prev);
      setSelectedColumn(prev.suggested_column || prev.columns[0] || '');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to parse CSV file.');
      setSelectedFile(null);
    } finally {
      setLoadingPreview(false);
    }
  };

  const handleRunBatch = async () => {
    if (!selectedFile || !selectedColumn) {
      setError('Please upload a CSV file and select the message column first.');
      return;
    }
    setError(null);
    setLoadingAnalyze(true);
    try {
      const res = await analyzeBatchCsv(selectedFile, selectedColumn);
      setAnalysis(res);
      setFilter('ALL');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Batch analysis failed.');
    } finally {
      setLoadingAnalyze(false);
    }
  };

  const handleExportCsv = () => {
    if (!analysis) return;
    const rowsToExport = filter === 'ALL' ? analysis.results : filteredResults;
    const csvText = buildBatchExportCsv(rowsToExport);
    const stem = analysis.filename.replace(/\.csv$/i, '');
    downloadCsvFile(`${stem}_scam_shield_results.csv`, csvText);
  };

  const handleDownloadDemoCsv = () => {
    downloadCsvFile('bangla_scam_shield_demo_messages.csv', SAMPLE_DEMO_CSV);
  };

  const filteredResults = useMemo(() => {
    if (!analysis) return [];
    const q = searchQuery.trim().toLowerCase();
    return analysis.results.filter((row) => {
      if (filter !== 'ALL' && row.prediction !== filter) return false;
      if (!q) return true;
      return (
        row.message_preview.toLowerCase().includes(q) ||
        row.estimated_language.toLowerCase().includes(q) ||
        row.detected_signals.some((s) => s.toLowerCase().includes(q))
      );
    });
  }, [analysis, filter, searchQuery]);

  return (
    <div className="container page-enter">
      <div className="page-header">
        <span className="eyebrow">IN-MEMORY CSV PROCESSING</span>
        <h1 className="page-title">Batch Message Scanner</h1>
        <p className="page-subtitle">
          Upload a CSV file containing up to 500 Bangla, Banglish, English, or mixed messages.
          Files are analyzed locally in memory and never stored permanently.
        </p>
      </div>

      {/* UPLOAD & COLUMN CONFIG */}
      <section className={`cyber-card ${styles.uploadCard}`}>
        <div className={styles.uploadTop}>
          <div className={styles.dropzone}>
            <div className={styles.dropIcon}>
              <UploadCsvIcon size={24} />
            </div>
            <div>
              <h2 className={styles.dropTitle}>
                {selectedFile ? selectedFile.name : 'Choose a CSV File to Inspect'}
              </h2>
              <p className={styles.dropSub}>
                UTF-8 CSV recommended &middot; Max 5 MB &middot; Up to 500 messages analyzed per batch
              </p>
            </div>
            <div className={styles.dropButtons}>
              <input
                ref={fileInputRef}
                type="file"
                accept=".csv,text/csv"
                aria-label="Upload CSV file"
                className={styles.hiddenFileInput}
                onChange={(e) => void handleFileSelected(e.target.files?.[0] ?? null)}
              />
              <button
                type="button"
                className="btn btn-primary"
                onClick={() => fileInputRef.current?.click()}
                disabled={loadingPreview || loadingAnalyze}
              >
                <UploadCsvIcon size={16} />
                <span>{selectedFile ? 'Replace CSV' : 'Upload CSV'}</span>
              </button>
              <button
                type="button"
                className="btn btn-secondary"
                onClick={handleDownloadDemoCsv}
              >
                <DownloadIcon size={16} />
                <span>Download Demo CSV</span>
              </button>
            </div>
          </div>
        </div>

        {error && (
          <div className={styles.errorBanner} role="alert">
            <AlertTriangleIcon size={16} />
            <span>{error}</span>
          </div>
        )}

        {loadingPreview && (
          <p className={styles.loadingText}>Validating CSV headers and previewing rows...</p>
        )}

        {/* PREVIEW & COLUMN SELECTOR */}
        {preview && (
          <div className={styles.previewSection}>
            <div className={styles.configRow}>
              <div className={styles.selectGroup}>
                <label htmlFor="csv-column-select" className={styles.selectLabel}>
                  Message Column
                </label>
                <select
                  id="csv-column-select"
                  className={styles.selectInput}
                  value={selectedColumn}
                  onChange={(e) => setSelectedColumn(e.target.value)}
                >
                  {preview.columns.map((col) => (
                    <option key={col} value={col}>
                      {col}
                    </option>
                  ))}
                </select>
              </div>

              <div className={styles.previewStats}>
                <span>
                  Rows detected: <strong className="mono">{preview.total_rows}</strong>
                </span>
                {preview.will_truncate && (
                  <span className="status-badge status-promotional">
                    Capped at {preview.max_batch_rows} rows
                  </span>
                )}
              </div>

              <button
                type="button"
                className="btn btn-primary"
                onClick={() => void handleRunBatch()}
                disabled={loadingAnalyze || !selectedColumn}
              >
                <ScanIcon size={17} />
                <span>{loadingAnalyze ? 'Analyzing Batch...' : 'Analyze Messages'}</span>
              </button>
            </div>

            <div className={styles.previewTableWrap}>
              <table className={styles.dataTable}>
                <thead>
                  <tr>
                    {preview.columns.map((col) => (
                      <th
                        key={col}
                        className={col === selectedColumn ? styles.selectedColHeader : undefined}
                      >
                        {col}
                        {col === selectedColumn && ' ★'}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {preview.preview_rows.map((row, idx) => (
                    <tr key={idx}>
                      {preview.columns.map((col) => (
                        <td key={col} className="bn-text">
                          {row[col]}
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </section>

      {/* BATCH RESULTS */}
      {analysis && (
        <section className={styles.resultsSection} aria-live="polite">
          <div className={styles.summaryGrid}>
            <div className={`cyber-card ${styles.summaryCard}`}>
              <span className={styles.summaryLabel}>ANALYZED</span>
              <strong className={`mono ${styles.summaryValue}`}>{analysis.analyzed_rows}</strong>
              <span className={styles.summarySub}>
                in {analysis.processing_time_ms.toFixed(0)} ms locally
              </span>
            </div>
            <div className={`cyber-card ${styles.summaryCard} ${styles.cardSuspicious}`}>
              <span className={styles.summaryLabel}>SUSPICIOUS</span>
              <strong className={`mono ${styles.summaryValue}`}>
                {analysis.counts.SUSPICIOUS}
              </strong>
              <span className={styles.summarySub}>flagged for caution</span>
            </div>
            <div className={`cyber-card ${styles.summaryCard} ${styles.cardPromo}`}>
              <span className={styles.summaryLabel}>PROMOTIONAL</span>
              <strong className={`mono ${styles.summaryValue}`}>
                {analysis.counts.PROMOTIONAL}
              </strong>
              <span className={styles.summarySub}>commercial / marketing</span>
            </div>
            <div className={`cyber-card ${styles.summaryCard} ${styles.cardSafe}`}>
              <span className={styles.summaryLabel}>SAFE / NORMAL</span>
              <strong className={`mono ${styles.summaryValue}`}>{analysis.counts.SAFE}</strong>
              <span className={styles.summarySub}>
                avg conf {(analysis.average_confidence * 100).toFixed(1)}%
              </span>
            </div>
          </div>

          <div className={`cyber-card ${styles.resultsCard}`}>
            <div className={styles.resultsToolbar}>
              <div className={styles.filterTabs} role="tablist" aria-label="Filter results">
                {(
                  [
                    ['ALL', `All (${analysis.analyzed_rows})`],
                    ['SUSPICIOUS', `Suspicious (${analysis.counts.SUSPICIOUS})`],
                    ['PROMOTIONAL', `Promotional (${analysis.counts.PROMOTIONAL})`],
                    ['SAFE', `Safe (${analysis.counts.SAFE})`],
                  ] as [FilterMode, string][]
                ).map(([mode, label]) => (
                  <button
                    key={mode}
                    type="button"
                    role="tab"
                    aria-selected={filter === mode}
                    className={`${styles.filterTab} ${filter === mode ? styles.filterTabActive : ''}`}
                    onClick={() => setFilter(mode)}
                  >
                    {label}
                  </button>
                ))}
              </div>

              <div className={styles.toolbarRight}>
                <input
                  type="search"
                  className={styles.searchInput}
                  placeholder="Filter messages or signals..."
                  aria-label="Filter analyzed messages"
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                />
                <button
                  type="button"
                  className="btn btn-secondary"
                  onClick={handleExportCsv}
                >
                  <DownloadIcon size={16} />
                  <span>Export CSV</span>
                </button>
              </div>
            </div>

            <div className={styles.resultsTableWrap}>
              <table className={styles.dataTable}>
                <thead>
                  <tr>
                    <th>#</th>
                    <th>Category</th>
                    <th>Confidence</th>
                    <th>Language (Est.)</th>
                    <th>Detected Signals</th>
                    <th>Message Preview</th>
                  </tr>
                </thead>
                <tbody>
                  {filteredResults.length === 0 ? (
                    <tr>
                      <td colSpan={6} className={styles.emptyTableCell}>
                        No messages match the current filter.
                      </td>
                    </tr>
                  ) : (
                    filteredResults.map((row) => (
                      <tr key={row.row_index}>
                        <td className="mono">{row.row_index}</td>
                        <td>
                          <span
                            className={`status-badge ${
                              row.prediction === 'SUSPICIOUS'
                                ? 'status-suspicious'
                                : row.prediction === 'PROMOTIONAL'
                                  ? 'status-promotional'
                                  : 'status-safe'
                            }`}
                          >
                            {row.prediction}
                          </span>
                        </td>
                        <td className="mono">{(row.confidence * 100).toFixed(1)}%</td>
                        <td>{row.estimated_language}</td>
                        <td>
                          {row.detected_signals.length > 0 ? (
                            <div className={styles.signalChips}>
                              {row.detected_signals.map((sig) => (
                                <span key={sig} className={styles.miniSignal}>
                                  {sig}
                                </span>
                              ))}
                            </div>
                          ) : (
                            <span className={styles.noSignalText}>ML pattern only</span>
                          )}
                        </td>
                        <td className={`bn-text ${styles.msgCell}`}>{row.message_preview}</td>
                      </tr>
                    ))
                  )}
                </tbody>
              </table>
            </div>
          </div>

          <div className="disclaimer-bar" style={{ marginTop: 18 }}>
            <InfoCircleIcon size={16} />
            <span>{analysis.disclaimer}</span>
          </div>
        </section>
      )}
    </div>
  );
};
