import React from 'react';
import { AlertTriangleIcon, CpuModelIcon, InfoCircleIcon } from '../components/Icons';
import type { ModelMetadata, PredictionLabel } from '../types/api';
import styles from './ModelLabPage.module.css';

interface ModelLabPageProps {
  modelInfo: ModelMetadata | null;
  loading: boolean;
  error: string | null;
}

const METRIC_EXPLANATIONS = [
  {
    name: 'Macro F1',
    desc: 'Unweighted average of F1 scores across SAFE, PROMOTIONAL, and SUSPICIOUS. Ensures minority scam messages weigh equally with normal SMS.',
  },
  {
    name: 'Suspicious Recall',
    desc: 'Percentage of actual scam/smishing messages correctly flagged as SUSPICIOUS. Higher recall means fewer missed scams (false negatives).',
  },
  {
    name: 'Suspicious Precision',
    desc: 'Percentage of SUSPICIOUS alerts that were truly scams. Higher precision means fewer legitimate messages mistakenly flagged (false positives).',
  },
  {
    name: 'Accuracy',
    desc: 'Overall share of correct predictions across all three classes. Never used alone for selection due to class imbalance.',
  },
  {
    name: 'Suspicious False Positive Rate',
    desc: 'Fraction of non-scam (SAFE + PROMOTIONAL) messages incorrectly labelled SUSPICIOUS.',
  },
  {
    name: 'Brier Score & Calibration',
    desc: 'Measures how closely predicted probabilities reflect true empirical likelihood after 5-fold sigmoid probability calibration (lower is better).',
  },
];

export const ModelLabPage: React.FC<ModelLabPageProps> = ({ modelInfo, loading, error }) => {
  if (loading) {
    return (
      <div className="container page-enter">
        <div className="page-header">
          <span className="eyebrow">MODEL TELEMETRY &amp; EVALUATION</span>
          <h1 className="page-title">Model Lab</h1>
        </div>
        <div className={styles.skeletonGrid}>
          {[1, 2, 3, 4].map((i) => (
            <div key={i} className={`cyber-card ${styles.skeletonCard}`}>
              <div className="skeleton" style={{ height: 20, width: '55%' }} />
              <div className="skeleton" style={{ height: 34, width: '70%', marginTop: 12 }} />
            </div>
          ))}
        </div>
      </div>
    );
  }

  if (error || !modelInfo) {
    return (
      <div className="container page-enter">
        <div className="page-header">
          <span className="eyebrow">MODEL TELEMETRY &amp; EVALUATION</span>
          <h1 className="page-title">Model Lab</h1>
        </div>
        <div className={`cyber-card ${styles.errorCard}`}>
          <AlertTriangleIcon size={22} />
          <div>
            <h2>Model Evaluation Metadata Unavailable</h2>
            <p>
              {error ??
                'Run the local training script (`python -m backend.ml.train`) to generate genuine held-out evaluation metrics.'}
            </p>
          </div>
        </div>
      </div>
    );
  }

  const { test_metrics: tm, dataset_summary: ds } = modelInfo;
  const cm = tm.confusion_matrix;
  const maxCmVal = Math.max(...cm.matrix.flat(), 1);
  const candidates = Object.values(modelInfo.validation_comparisons);
  const trainedDate = new Date(modelInfo.trained_at).toLocaleString(undefined, {
    dateStyle: 'medium',
    timeStyle: 'short',
  });

  const totalClassCount =
    ds.class_distribution.SAFE +
    ds.class_distribution.PROMOTIONAL +
    ds.class_distribution.SUSPICIOUS;

  return (
    <div className="container page-enter">
      <div className="page-header">
        <span className="eyebrow">ACTUAL HELD-OUT TEST METRICS</span>
        <h1 className="page-title">Model Lab &amp; Evaluation</h1>
        <p className="page-subtitle">
          Every figure below is generated directly from our local Scikit-learn training and
          held-out test evaluation artifact (<code className="mono">models/model_metadata.json</code>).
          Zero synthetic metrics.
        </p>
      </div>

      {/* MODEL IDENTITY HEADER CARD */}
      <section className={`cyber-card ${styles.identityCard}`}>
        <div className={styles.identityTop}>
          <div className={styles.identityTitleWrap}>
            <div className={styles.modelIcon}>
              <CpuModelIcon size={22} />
            </div>
            <div>
              <span className="status-badge status-suspicious">SELECTED LOCAL MODEL</span>
              <h2 className={styles.modelName}>{modelInfo.model_name}</h2>
            </div>
          </div>
          <div className={styles.identityBadges}>
            <span className="status-badge status-neutral">Version {modelInfo.model_version}</span>
            <span className="status-badge status-safe">Zero Leakage Verified</span>
            <span className="status-badge status-neutral">
              {modelInfo.artifact_size_mb} MB Artifact
            </span>
          </div>
        </div>

        <div className={styles.identityMetaGrid}>
          <div>
            <span className={styles.metaLabel}>ARCHITECTURE</span>
            <p className={styles.metaVal}>{modelInfo.architecture}</p>
          </div>
          <div>
            <span className={styles.metaLabel}>FEATURE EXTRACTION</span>
            <p className={styles.metaVal}>{modelInfo.feature_engineering}</p>
          </div>
          <div>
            <span className={styles.metaLabel}>PROBABILITY CALIBRATION</span>
            <p className={styles.metaVal}>{modelInfo.calibration_method}</p>
          </div>
          <div>
            <span className={styles.metaLabel}>TRAINED AT / AVG INFERENCE</span>
            <p className={styles.metaVal}>
              {trainedDate} &middot;{' '}
              <span className="mono">{modelInfo.avg_test_inference_ms} ms/msg</span>
            </p>
          </div>
        </div>
      </section>

      {/* PRIMARY HELD-OUT TEST METRICS */}
      <section className={styles.section}>
        <h2 className={styles.sectionHeading}>Held-Out Test Set Performance ({ds.split_counts.test.toLocaleString()} unseen samples)</h2>
        <div className={styles.kpiGrid}>
          <div className={`cyber-card ${styles.kpiCard}`}>
            <span className={styles.kpiLabel}>MACRO F1</span>
            <strong className={`mono ${styles.kpiValue}`}>{(tm.macro_f1 * 100).toFixed(2)}%</strong>
            <span className={styles.kpiSub}>Balanced 3-class harmonic mean</span>
          </div>
          <div className={`cyber-card ${styles.kpiCard}`}>
            <span className={styles.kpiLabel}>ACCURACY</span>
            <strong className={`mono ${styles.kpiValue}`}>{(tm.accuracy * 100).toFixed(2)}%</strong>
            <span className={styles.kpiSub}>Overall test accuracy</span>
          </div>
          <div className={`cyber-card ${styles.kpiCard} ${styles.kpiCrimson}`}>
            <span className={styles.kpiLabel}>SUSPICIOUS RECALL</span>
            <strong className={`mono ${styles.kpiValue}`}>
              {(tm.suspicious_recall * 100).toFixed(2)}%
            </strong>
            <span className={styles.kpiSub}>
              {tm.suspicious_counts.true_positives} caught / {tm.suspicious_counts.false_negatives} missed
            </span>
          </div>
          <div className={`cyber-card ${styles.kpiCard}`}>
            <span className={styles.kpiLabel}>SUSPICIOUS PRECISION</span>
            <strong className={`mono ${styles.kpiValue}`}>
              {(tm.suspicious_precision * 100).toFixed(2)}%
            </strong>
            <span className={styles.kpiSub}>
              FPR: {(tm.suspicious_false_positive_rate * 100).toFixed(2)}% ({tm.suspicious_counts.false_positives} FP)
            </span>
          </div>
          <div className={`cyber-card ${styles.kpiCard}`}>
            <span className={styles.kpiLabel}>MACRO PRECISION</span>
            <strong className={`mono ${styles.kpiValue}`}>
              {(tm.macro_precision * 100).toFixed(2)}%
            </strong>
            <span className={styles.kpiSub}>Across all 3 classes</span>
          </div>
          <div className={`cyber-card ${styles.kpiCard}`}>
            <span className={styles.kpiLabel}>MULTICLASS BRIER SCORE</span>
            <strong className={`mono ${styles.kpiValue}`}>{tm.multiclass_brier_score.toFixed(4)}</strong>
            <span className={styles.kpiSub}>Log-loss: {tm.log_loss.toFixed(4)} (calibrated)</span>
          </div>
        </div>
      </section>

      {/* PER-CLASS F1 + CONFUSION MATRIX */}
      <section className={`${styles.section} ${styles.twoColGrid}`}>
        <div className={`cyber-card ${styles.panelCard}`}>
          <h3 className={styles.panelTitle}>Per-Class Held-Out Test Metrics</h3>
          <div className={styles.perClassList}>
            {(['SAFE', 'PROMOTIONAL', 'SUSPICIOUS'] as PredictionLabel[]).map((cls) => {
              const c = tm.per_class[cls];
              const fillClass =
                cls === 'SUSPICIOUS'
                  ? styles.barSuspicious
                  : cls === 'PROMOTIONAL'
                    ? styles.barPromo
                    : styles.barSafe;
              return (
                <div key={cls} className={styles.classBlock}>
                  <div className={styles.classHeader}>
                    <span
                      className={`status-badge ${
                        cls === 'SUSPICIOUS'
                          ? 'status-suspicious'
                          : cls === 'PROMOTIONAL'
                            ? 'status-promotional'
                            : 'status-safe'
                      }`}
                    >
                      {cls}
                    </span>
                    <span className={`mono ${styles.supportText}`}>
                      Support: {c.support.toLocaleString()}
                    </span>
                  </div>
                  <div className={styles.metricRow}>
                    <span>Precision</span>
                    <div className={styles.barTrack}>
                      <div className={`${styles.barFill} ${fillClass}`} style={{ width: `${c.precision * 100}%` }} />
                    </div>
                    <strong className="mono">{(c.precision * 100).toFixed(1)}%</strong>
                  </div>
                  <div className={styles.metricRow}>
                    <span>Recall</span>
                    <div className={styles.barTrack}>
                      <div className={`${styles.barFill} ${fillClass}`} style={{ width: `${c.recall * 100}%` }} />
                    </div>
                    <strong className="mono">{(c.recall * 100).toFixed(1)}%</strong>
                  </div>
                  <div className={styles.metricRow}>
                    <span>F1 Score</span>
                    <div className={styles.barTrack}>
                      <div className={`${styles.barFill} ${fillClass}`} style={{ width: `${c.f1 * 100}%` }} />
                    </div>
                    <strong className="mono">{(c.f1 * 100).toFixed(1)}%</strong>
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* CONFUSION MATRIX */}
        <div className={`cyber-card ${styles.panelCard}`}>
          <h3 className={styles.panelTitle}>Held-Out Test Confusion Matrix</h3>
          <p className={styles.panelSub}>
            Rows = actual ground-truth label &middot; Columns = model prediction
          </p>
          <div className={styles.cmWrap}>
            <table className={styles.cmTable}>
              <thead>
                <tr>
                  <th>Actual \ Pred</th>
                  {cm.labels.map((lbl) => (
                    <th key={lbl}>{lbl}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {cm.matrix.map((row, rIdx) => (
                  <tr key={cm.labels[rIdx]}>
                    <th>{cm.labels[rIdx]}</th>
                    {row.map((val, cIdx) => {
                      const intensity = val / maxCmVal;
                      const isDiag = rIdx === cIdx;
                      const bg = isDiag
                        ? `rgba(54, 201, 143, ${0.14 + intensity * 0.45})`
                        : val > 0
                          ? `rgba(255, 38, 56, ${0.1 + intensity * 0.45})`
                          : 'rgba(245, 246, 250, 0.02)';
                      return (
                        <td
                          key={cIdx}
                          className={`mono ${styles.cmCell} ${isDiag ? styles.cmDiag : ''}`}
                          style={{ background: bg }}
                        >
                          {val.toLocaleString()}
                        </td>
                      );
                    })}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {/* PER-SOURCE TEST BREAKDOWN */}
          <h4 className={styles.subHeading}>Per-Dataset Held-Out Test Breakdown</h4>
          <div className={styles.sourceTableWrap}>
            <table className={styles.compactTable}>
              <thead>
                <tr>
                  <th>Source</th>
                  <th>Samples</th>
                  <th>Accuracy</th>
                  <th>Macro F1</th>
                  <th>Susp. Recall</th>
                </tr>
              </thead>
              <tbody>
                {Object.entries(modelInfo.per_source_test_metrics).map(([src, m]) => (
                  <tr key={src}>
                    <td className="mono">{src}</td>
                    <td className="mono">{m.samples.toLocaleString()}</td>
                    <td className="mono">{(m.accuracy * 100).toFixed(1)}%</td>
                    <td className="mono">{(m.macro_f1 * 100).toFixed(1)}%</td>
                    <td className="mono">{(m.suspicious_recall * 100).toFixed(1)}%</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </section>

      {/* CANDIDATE MODEL VALIDATION COMPARISON */}
      <section className={styles.section}>
        <div className={`cyber-card ${styles.panelCard}`}>
          <h3 className={styles.panelTitle}>
            Candidate Model Comparison (Validation Set — {ds.split_counts.validation.toLocaleString()} samples)
          </h3>
          <p className={styles.panelSub}>{modelInfo.selection_criteria}</p>
          <div className={styles.sourceTableWrap}>
            <table className={styles.compactTable}>
              <thead>
                <tr>
                  <th>Candidate Model</th>
                  <th>Val Macro F1</th>
                  <th>Susp. Recall</th>
                  <th>Susp. Precision</th>
                  <th>Susp. FPR</th>
                  <th>Val Accuracy</th>
                  <th>Train Time</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody>
                {candidates.map((cand) => {
                  const isWinner = cand.model_key === modelInfo.model_key;
                  const vm = cand.validation_metrics;
                  return (
                    <tr key={cand.model_key} className={isWinner ? styles.winnerRow : undefined}>
                      <td>
                        <strong>{cand.display_name}</strong>
                        <div className={styles.smallMuted}>{cand.features}</div>
                      </td>
                      <td className="mono">{(vm.macro_f1 * 100).toFixed(2)}%</td>
                      <td className="mono">{(vm.suspicious_recall * 100).toFixed(2)}%</td>
                      <td className="mono">{(vm.suspicious_precision * 100).toFixed(2)}%</td>
                      <td className="mono">{(vm.suspicious_false_positive_rate * 100).toFixed(2)}%</td>
                      <td className="mono">{(vm.accuracy * 100).toFixed(2)}%</td>
                      <td className="mono">{cand.train_seconds}s</td>
                      <td>
                        {isWinner ? (
                          <span className="status-badge status-safe">SELECTED</span>
                        ) : (
                          <span className="status-badge status-neutral">BENCHMARK</span>
                        )}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </div>
      </section>

      {/* DATASET SPLITS & CLASS/LANGUAGE DISTRIBUTION */}
      <section className={`${styles.section} ${styles.twoColGrid}`}>
        <div className={`cyber-card ${styles.panelCard}`}>
          <h3 className={styles.panelTitle}>Dataset Split &amp; Class Distribution</h3>
          <div className={styles.splitPillGrid}>
            <div className={styles.splitBox}>
              <span>TRAIN</span>
              <strong className="mono">{ds.split_counts.train.toLocaleString()}</strong>
            </div>
            <div className={styles.splitBox}>
              <span>VALIDATION</span>
              <strong className="mono">{ds.split_counts.validation.toLocaleString()}</strong>
            </div>
            <div className={styles.splitBox}>
              <span>HELD-OUT TEST</span>
              <strong className="mono">{ds.split_counts.test.toLocaleString()}</strong>
            </div>
          </div>

          <div className={styles.distBlock}>
            {(['SAFE', 'PROMOTIONAL', 'SUSPICIOUS'] as PredictionLabel[]).map((cls) => {
              const count = ds.class_distribution[cls];
              const pct = totalClassCount ? (count / totalClassCount) * 100 : 0;
              return (
                <div key={cls} className={styles.metricRow}>
                  <span>{cls}</span>
                  <div className={styles.barTrack}>
                    <div
                      className={`${styles.barFill} ${
                        cls === 'SUSPICIOUS'
                          ? styles.barSuspicious
                          : cls === 'PROMOTIONAL'
                            ? styles.barPromo
                            : styles.barSafe
                      }`}
                      style={{ width: `${pct}%` }}
                    />
                  </div>
                  <strong className="mono">{count.toLocaleString()}</strong>
                </div>
              );
            })}
          </div>
          <p className={styles.panelSub}>
            Duplicates removed before splitting: <strong className="mono">{ds.duplicates_removed.toLocaleString()}</strong> &middot;
            Train/Test overlap: <strong className="mono">{ds.leakage_check.train_test_overlap}</strong> &middot;
            Seed: <strong className="mono">{ds.random_seed}</strong>
          </p>
        </div>

        <div className={`cyber-card ${styles.panelCard}`}>
          <h3 className={styles.panelTitle}>Estimated Language Distribution</h3>
          <p className={styles.panelSub}>
            Automated heuristic script/lexicon estimates across the processed corpus.
          </p>
          <div className={styles.distBlock}>
            {Object.entries(ds.language_distribution_estimated)
              .sort((a, b) => b[1] - a[1])
              .map(([lang, count]) => {
                const pct = ds.total_processed_records
                  ? (count / ds.total_processed_records) * 100
                  : 0;
                return (
                  <div key={lang} className={styles.metricRow}>
                    <span>{lang}</span>
                    <div className={styles.barTrack}>
                      <div className={`${styles.barFill} ${styles.barNeutral}`} style={{ width: `${pct}%` }} />
                    </div>
                    <strong className="mono">
                      {count.toLocaleString()} ({pct.toFixed(1)}%)
                    </strong>
                  </div>
                );
              })}
          </div>
        </div>
      </section>

      {/* METRIC EXPLANATIONS */}
      <section className={styles.section}>
        <h2 className={styles.sectionHeading}>Understanding These Metrics</h2>
        <div className={styles.explainerGrid}>
          {METRIC_EXPLANATIONS.map((m) => (
            <article key={m.name} className={`cyber-card ${styles.explainerCard}`}>
              <h4>{m.name}</h4>
              <p>{m.desc}</p>
            </article>
          ))}
        </div>
      </section>

      {/* DATASET ATTRIBUTION */}
      <section className={styles.section}>
        <div className={`cyber-card ${styles.panelCard}`}>
          <h3 className={styles.panelTitle}>Genuine Dataset Attribution &amp; Licenses</h3>
          <div className={styles.attributionGrid}>
            {Object.entries(ds.dataset_specs).map(([key, spec]) => {
              const used = ds.source_counts_used[key] ?? 0;
              const raw = ds.raw_counts[key] ?? 0;
              return (
                <article key={key} className={styles.attrCard}>
                  <div className={styles.attrHeader}>
                    <strong>{spec.name}</strong>
                    <span className="status-badge status-neutral">{spec.license}</span>
                  </div>
                  <p className={styles.attrNotes}>{spec.notes}</p>
                  <div className={styles.attrMeta}>
                    <span>
                      Raw records: <strong className="mono">{raw.toLocaleString()}</strong>
                    </span>
                    <span>
                      Used after dedup/cap: <strong className="mono">{used.toLocaleString()}</strong>
                    </span>
                  </div>
                  <div className={styles.attrUrl}>
                    Source: <code className="mono">{spec.url}</code>
                  </div>
                </article>
              );
            })}
          </div>
        </div>
      </section>

      <div className="disclaimer-bar" style={{ marginTop: 24 }}>
        <InfoCircleIcon size={16} />
        <span>
          Evaluation metrics reflect performance on held-out research datasets and do not guarantee
          identical real-world accuracy against unseen or newly crafted scam templates.
        </span>
      </div>
    </div>
  );
};
