import React from 'react';
import { Link } from 'react-router-dom';
import { BrandLogo } from '../components/BrandLogo';
import {
  CpuModelIcon,
  InfoCircleIcon,
  LanguageIcon,
  LinkInspectIcon,
  LockOfflineIcon,
  ScanIcon,
  ShieldCheckIcon,
  UploadCsvIcon,
} from '../components/Icons';
import { ScannerPanel } from '../components/ScannerPanel';
import { ShieldRadarIllustration } from '../components/ShieldRadarIllustration';
import type { HealthResponse, ModelMetadata } from '../types/api';
import styles from './OverviewPage.module.css';

interface OverviewPageProps {
  health: HealthResponse | null;
  modelInfo: ModelMetadata | null;
  loading: boolean;
}

const FEATURES = [
  {
    icon: <CpuModelIcon size={20} />,
    title: 'Genuine Local Scikit-learn ML',
    desc: 'Trained locally on real Bangla, Banglish, and English SMS corpora using Word + Character TF-IDF and probability calibration — no third-party AI APIs.',
  },
  {
    icon: <ShieldCheckIcon size={20} />,
    title: 'Transparent Security Signals',
    desc: 'Supplementary rule engine flags OTP/PIN requests, account suspension threats, lottery bait, and advance-fee patterns across Bangla, Banglish, and English.',
  },
  {
    icon: <LinkInspectIcon size={20} />,
    title: 'Offline URL Pattern Inspector',
    desc: 'Extracts links and inspects domain structure, shorteners, raw IP links, punycode, and lookalike cues without ever visiting the URL.',
  },
  {
    icon: <UploadCsvIcon size={20} />,
    title: 'Batch CSV Message Analysis',
    desc: 'Upload CSV datasets up to 500 messages in memory, filter suspicious entries, and export Bengali-safe UTF-8 CSV reports.',
  },
  {
    icon: <LanguageIcon size={20} />,
    title: 'Bangla, Banglish & Mixed Support',
    desc: 'Bengali-aware Unicode tokenization preserves vowel marks (kar) and hasanta while character n-grams capture Banglish spelling variations.',
  },
  {
    icon: <LockOfflineIcon size={20} />,
    title: 'Privacy-Conscious Local Runtime',
    desc: 'Zero API keys, zero external inference calls, zero analytics trackers, and zero raw message logging by default.',
  },
];

export const OverviewPage: React.FC<OverviewPageProps> = ({ health, modelInfo, loading }) => {
  const totalRecords = modelInfo?.dataset_summary.total_processed_records;
  const macroF1 = modelInfo?.test_metrics.macro_f1;
  const suspRecall = modelInfo?.test_metrics.suspicious_recall;
  const sourcesCount = modelInfo
    ? Object.keys(modelInfo.dataset_summary.source_counts_used).length
    : null;

  return (
    <div className="page-enter">
      {/* HERO SECTION */}
      <section className={styles.heroSection}>
        <div className={`container ${styles.heroGrid}`}>
          <div className={styles.heroCopy}>
            <div className={styles.heroBadgeRow}>
              <span className="eyebrow">LOCAL CYBER INTELLIGENCE PLATFORM</span>
              <span className={styles.offlinePill}>
                <LockOfflineIcon size={13} />
                <span>OFFLINE ML ENGINE</span>
              </span>
            </div>

            <div className={styles.heroLogoBlock}>
              <BrandLogo variant="full" size="lg" animated />
            </div>

            <h1 className={styles.heroTitle}>
              Detect Bangla, Banglish &amp; English SMS Scams{' '}
              <span className={styles.crimsonAccent}>Locally.</span>
            </h1>

            <p className={styles.heroLead}>
              A locally trained Machine Learning and NLP security platform built to identify{' '}
              <strong>SAFE</strong>, <strong>PROMOTIONAL</strong>, and{' '}
              <strong>SUSPICIOUS</strong> messages across Bangladeshi communication patterns —
              without external AI APIs or cloud dependencies.
            </p>

            <div className={styles.heroActions}>
              <Link to="/scan" className="btn btn-primary">
                <ScanIcon size={18} />
                <span>Open Message Scanner</span>
              </Link>
              <Link to="/model-lab" className="btn btn-secondary">
                <CpuModelIcon size={18} />
                <span>Inspect Model Lab</span>
              </Link>
              <Link to="/batch" className="btn btn-ghost">
                <UploadCsvIcon size={17} />
                <span>Batch CSV Scan</span>
              </Link>
            </div>
          </div>

          <div className={styles.heroVisual}>
            <ShieldRadarIllustration />
          </div>
        </div>
      </section>

      {/* REAL MODEL & DATASET TELEMETRY STRIP */}
      <section className="container">
        <div className={styles.metricsStrip}>
          <div className={`cyber-card ${styles.metricTile}`}>
            <span className={styles.metricLabel}>LOCAL MODEL STATUS</span>
            {loading ? (
              <div className={`skeleton ${styles.metricSkeleton}`} />
            ) : (
              <>
                <strong className={styles.metricValue}>
                  {health?.model_loaded ? 'Active & Offline-Ready' : 'Not Loaded'}
                </strong>
                <span className={styles.metricSub}>
                  {modelInfo?.model_name ?? 'Waiting for local backend'}
                </span>
              </>
            )}
          </div>

          <div className={`cyber-card ${styles.metricTile}`}>
            <span className={styles.metricLabel}>HELD-OUT TEST MACRO F1</span>
            {loading ? (
              <div className={`skeleton ${styles.metricSkeleton}`} />
            ) : (
              <>
                <strong className={`mono ${styles.metricValue}`}>
                  {macroF1 !== undefined ? `${(macroF1 * 100).toFixed(2)}%` : '—'}
                </strong>
                <span className={styles.metricSub}>
                  Measured on unseen test partition (3 classes)
                </span>
              </>
            )}
          </div>

          <div className={`cyber-card ${styles.metricTile}`}>
            <span className={styles.metricLabel}>SUSPICIOUS CLASS RECALL</span>
            {loading ? (
              <div className={`skeleton ${styles.metricSkeleton}`} />
            ) : (
              <>
                <strong className={`mono ${styles.metricValue}`}>
                  {suspRecall !== undefined ? `${(suspRecall * 100).toFixed(2)}%` : '—'}
                </strong>
                <span className={styles.metricSub}>
                  Actual held-out scam/smishing detection recall
                </span>
              </>
            )}
          </div>

          <div className={`cyber-card ${styles.metricTile}`}>
            <span className={styles.metricLabel}>DEDUPLICATED REAL CORPUS</span>
            {loading ? (
              <div className={`skeleton ${styles.metricSkeleton}`} />
            ) : (
              <>
                <strong className={`mono ${styles.metricValue}`}>
                  {totalRecords !== undefined ? totalRecords.toLocaleString() : '—'}
                </strong>
                <span className={styles.metricSub}>
                  {sourcesCount !== null
                    ? `${sourcesCount} genuine labelled dataset source(s)`
                    : 'Real open-licensed SMS datasets'}
                </span>
              </>
            )}
          </div>
        </div>
      </section>

      {/* LIVE MESSAGE SCANNER PREVIEW */}
      <section className={`container ${styles.sectionBlock}`}>
        <div className={styles.sectionHeader}>
          <div>
            <span className="eyebrow">LIVE INTERACTIVE PREVIEW</span>
            <h2 className={styles.sectionTitle}>Test the Local ML Scanner Right Now</h2>
          </div>
          <Link to="/scan" className="btn btn-secondary">
            Full Scanner Workspace
          </Link>
        </div>

        <ScannerPanel compact />
      </section>

      {/* CAPABILITIES GRID */}
      <section className={`container ${styles.sectionBlock}`}>
        <div className={styles.sectionHeader}>
          <div>
            <span className="eyebrow">ENGINEERED FOR TRANSPARENCY</span>
            <h2 className={styles.sectionTitle}>Core Platform Capabilities</h2>
          </div>
        </div>

        <div className={styles.featuresGrid}>
          {FEATURES.map((feat) => (
            <article key={feat.title} className={`cyber-card cyber-card-interactive ${styles.featureCard}`}>
              <div className={styles.featureIcon}>{feat.icon}</div>
              <h3 className={styles.featureTitle}>{feat.title}</h3>
              <p className={styles.featureDesc}>{feat.desc}</p>
            </article>
          ))}
        </div>
      </section>

      {/* SAFETY DISCLAIMER */}
      <section className={`container ${styles.sectionBlock}`}>
        <div className="disclaimer-bar">
          <InfoCircleIcon size={18} />
          <div>
            <strong>Safety &amp; Accuracy Notice:</strong> This tool provides an automated risk
            assessment for educational and informational purposes. It can produce false positives
            and false negatives. Always verify suspicious communication through official channels.
          </div>
        </div>
      </section>
    </div>
  );
};
