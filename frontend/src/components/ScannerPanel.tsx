import React, { useEffect, useRef, useState } from 'react';
import { DEMO_SAMPLES } from '../data/demoSamples';
import { analyzeMessage } from '../services/api';
import type { AnalyzeResponse, PredictionLabel } from '../types/api';
import {
  AlertTriangleIcon,
  ClearIcon,
  ClipboardIcon,
  InfoCircleIcon,
  LanguageIcon,
  LinkInspectIcon,
  ScanIcon,
  ShieldCheckIcon,
  TagOfferIcon,
} from './Icons';
import styles from './ScannerPanel.module.css';

interface ScannerPanelProps {
  compact?: boolean;
  initialMessage?: string;
}

const MAX_CHARS = 4000;

const SCAN_STAGES = [
  '01 — Processing text',
  '02 — Checking language patterns',
  '03 — Running local ML model',
  '04 — Evaluating security signals',
  '05 — Preparing result',
];

function quickScriptEstimate(text: string): string {
  const trimmed = text.trim();
  if (!trimmed) return 'Awaiting input';
  // Strip URLs/emails before counting script letters so links don't skew Bangla messages as Mixed
  const withoutUrls = trimmed
    .replace(/https?:\/\/\S+|www\.\S+|\S+@\S+\.\S+/gi, ' ');
  const bnCount = (withoutUrls.match(/[\u0980-\u09FF]/g) || []).length;
  const latCount = (withoutUrls.match(/[A-Za-z]/g) || []).length;
  const total = bnCount + latCount;
  if (total === 0) return 'Symbols / Digits';
  const bnRatio = bnCount / total;
  if (bnRatio >= 0.8) return 'Bangla (estimate)';
  if (bnRatio >= 0.15) return 'Mixed (estimate)';
  return 'Latin / Banglish / English (estimate)';
}

function verdictMeta(prediction: PredictionLabel) {
  if (prediction === 'SUSPICIOUS') {
    return {
      toneClass: styles.verdictSuspicious,
      badgeClass: 'status-suspicious',
      icon: <AlertTriangleIcon size={22} />,
      accentColor: '#FF2638',
    };
  }
  if (prediction === 'PROMOTIONAL') {
    return {
      toneClass: styles.verdictPromotional,
      badgeClass: 'status-promotional',
      icon: <TagOfferIcon size={22} />,
      accentColor: '#F5B544',
    };
  }
  return {
    toneClass: styles.verdictSafe,
    badgeClass: 'status-safe',
    icon: <ShieldCheckIcon size={22} />,
    accentColor: '#36C98F',
  };
}

export const ScannerPanel: React.FC<ScannerPanelProps> = ({
  compact = false,
  initialMessage = '',
}) => {
  const [message, setMessage] = useState(initialMessage);
  const [result, setResult] = useState<AnalyzeResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isScanning, setIsScanning] = useState(false);
  const [activeStage, setActiveStage] = useState(0);
  const [activeSampleNote, setActiveSampleNote] = useState<string | null>(null);
  const textareaRef = useRef<HTMLTextAreaElement | null>(null);

  useEffect(() => {
    if (!isScanning) return;
    setActiveStage(0);
    const id = window.setInterval(() => {
      setActiveStage((prev) => (prev < SCAN_STAGES.length - 1 ? prev + 1 : prev));
    }, 95);
    return () => window.clearInterval(id);
  }, [isScanning]);

  const handleAnalyze = async (overrideText?: string) => {
    const targetText = (overrideText ?? message).trim();
    if (targetText.length < 2) {
      setError('Please enter or paste a message (at least 2 characters) before scanning.');
      return;
    }
    if (targetText.length > MAX_CHARS) {
      setError(`Message exceeds the ${MAX_CHARS.toLocaleString()} character limit.`);
      return;
    }

    setError(null);
    setIsScanning(true);

    try {
      const response = await analyzeMessage(targetText);
      setActiveStage(SCAN_STAGES.length - 1);
      setResult(response);
    } catch (err) {
      setResult(null);
      setError(
        err instanceof Error
          ? err.message
          : 'Could not reach the local ML backend. Make sure the FastAPI server is running.',
      );
    } finally {
      setIsScanning(false);
    }
  };

  const handleClear = () => {
    setMessage('');
    setResult(null);
    setError(null);
    setActiveSampleNote(null);
    textareaRef.current?.focus();
  };

  const handlePaste = async () => {
    setError(null);
    try {
      if (!navigator.clipboard?.readText) {
        setError('Clipboard paste is not supported in this browser context. Use Ctrl+V inside the text box.');
        return;
      }
      const clipText = await navigator.clipboard.readText();
      if (!clipText.trim()) {
        setError('Your clipboard is currently empty.');
        return;
      }
      setMessage(clipText.slice(0, MAX_CHARS));
      setActiveSampleNote(null);
    } catch {
      setError('Clipboard access was denied. Paste directly into the text area using Ctrl+V.');
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
      e.preventDefault();
      void handleAnalyze();
    }
  };

  const samplesToShow = compact ? DEMO_SAMPLES.slice(0, 4) : DEMO_SAMPLES;
  const liveLangPreview = quickScriptEstimate(message);

  return (
    <div className={`${styles.scannerGrid} ${compact ? styles.compactGrid : ''}`}>
      {/* LEFT: INPUT PANEL */}
      <section className={`cyber-card ${styles.inputCard}`} aria-label="Message scanner input">
        <div className={styles.cardHeader}>
          <div>
            <span className="eyebrow">LOCAL MESSAGE INSPECTOR</span>
            <h2 className={styles.cardTitle}>Paste SMS, WhatsApp, or Email Text</h2>
          </div>
          <span className={styles.langPreviewPill}>
            <LanguageIcon size={14} />
            <span>{liveLangPreview}</span>
          </span>
        </div>

        <div className={`${styles.textareaWrap} ${isScanning ? styles.textareaScanning : ''}`}>
          <textarea
            ref={textareaRef}
            id="scam-message-input"
            aria-label="Message text to analyze"
            className={`${styles.textarea} bn-text`}
            rows={compact ? 5 : 7}
            maxLength={MAX_CHARS}
            value={message}
            onChange={(e) => {
              setMessage(e.target.value);
              setActiveSampleNote(null);
              if (error) setError(null);
            }}
            onKeyDown={handleKeyDown}
            placeholder="এখানে বাংলা, Banglish, English বা মিশ্র বার্তা পেস্ট করুন... (Paste SMS, WhatsApp message, or email snippet to run local ML classification)"
          />
          {isScanning && <div className={styles.scanOverlayBeam} aria-hidden="true" />}
        </div>

        <div className={styles.inputMetaRow}>
          <span className={styles.charCounter}>
            <span className="mono">{message.length.toLocaleString()}</span> / {MAX_CHARS.toLocaleString()} chars
          </span>
          <span className={styles.shortcutHint}>
            Press <kbd className={styles.kbd}>Ctrl</kbd> + <kbd className={styles.kbd}>Enter</kbd> to scan
          </span>
        </div>

        {activeSampleNote && (
          <div className={styles.sampleNotice}>
            <InfoCircleIcon size={15} />
            <span>{activeSampleNote}</span>
          </div>
        )}

        {error && (
          <div className={styles.errorAlert} role="alert">
            <AlertTriangleIcon size={16} />
            <span>{error}</span>
          </div>
        )}

        <div className={styles.actionRow}>
          <button
            type="button"
            className="btn btn-primary"
            onClick={() => void handleAnalyze()}
            disabled={isScanning}
          >
            <ScanIcon size={18} />
            <span>{isScanning ? 'Scanning Locally...' : 'Analyze Message'}</span>
          </button>

          <div className={styles.secondaryActions}>
            <button
              type="button"
              className="btn btn-secondary"
              onClick={() => void handlePaste()}
              disabled={isScanning}
            >
              <ClipboardIcon size={16} />
              <span>Paste</span>
            </button>
            <button
              type="button"
              className="btn btn-ghost"
              onClick={handleClear}
              disabled={isScanning || (!message && !result && !error)}
            >
              <ClearIcon size={16} />
              <span>Clear</span>
            </button>
          </div>
        </div>

        {/* ILLUSTRATIVE DEMO SAMPLES */}
        <div className={styles.samplesSection}>
          <div className={styles.samplesHeader}>
            <span className={styles.samplesLabel}>ILLUSTRATIVE DEMO SAMPLES</span>
            <span className={styles.samplesSub}>Synthetic examples — not real-world alerts</span>
          </div>
          <div className={styles.sampleChips}>
            {samplesToShow.map((sample) => (
              <button
                key={sample.id}
                type="button"
                className={`${styles.sampleChip} ${
                  sample.categoryHint === 'SUSPICIOUS'
                    ? styles.chipSuspicious
                    : sample.categoryHint === 'PROMOTIONAL'
                      ? styles.chipPromo
                      : styles.chipSafe
                }`}
                onClick={() => {
                  setMessage(sample.message);
                  setActiveSampleNote(`Demo sample loaded (${sample.label}): ${sample.note}`);
                  setError(null);
                }}
              >
                <span className={styles.chipDot} />
                <span>{sample.label}</span>
              </button>
            ))}
          </div>
        </div>
      </section>

      {/* RIGHT: ANALYSIS RESULT PANEL */}
      <section className={`cyber-card ${styles.resultCard}`} aria-live="polite">
        {isScanning ? (
          <div className={styles.scanningState}>
            <div className={styles.scanHeaderBadge}>
              <span className={styles.livePulse} />
              <span>EXECUTING LOCAL PIPELINE</span>
            </div>
            <h3 className={styles.scanningTitle}>Inspecting Message Patterns...</h3>
            <ol className={styles.stageList}>
              {SCAN_STAGES.map((stageLabel, idx) => {
                const state =
                  idx < activeStage ? 'done' : idx === activeStage ? 'active' : 'pending';
                return (
                  <li key={stageLabel} className={`${styles.stageItem} ${styles[`stage_${state}`]}`}>
                    <span className={styles.stageDot} />
                    <span className="mono">{stageLabel}</span>
                  </li>
                );
              })}
            </ol>
          </div>
        ) : !result ? (
          <div className={styles.emptyState}>
            <div className={styles.emptyIconWrap}>
              <ScanIcon size={28} />
            </div>
            <h3 className={styles.emptyTitle}>Ready for Offline Threat Analysis</h3>
            <p className={styles.emptyDesc}>
              Submit any Bangla, Banglish, English, or code-mixed message to run our locally
              trained Scikit-learn classifier alongside the transparent rule-based warning engine
              and offline URL inspector.
            </p>
            <div className={styles.emptyCapabilities}>
              <span className="status-badge status-safe">SAFE / NORMAL</span>
              <span className="status-badge status-promotional">PROMOTIONAL</span>
              <span className="status-badge status-suspicious">SUSPICIOUS</span>
            </div>
          </div>
        ) : (
          (() => {
            const meta = verdictMeta(result.prediction);
            const confPercent = (result.confidence * 100).toFixed(1);

            return (
              <div className={styles.resultContent}>
                {/* VERDICT BANNER */}
                <div className={`${styles.verdictBanner} ${meta.toneClass}`}>
                  <div className={styles.verdictTop}>
                    <span className={`status-badge ${meta.badgeClass}`}>
                      {meta.icon}
                      <span>{result.display_label}</span>
                    </span>
                    <span className={styles.modelTag} title="Local model used">
                      {result.model_name} &middot; v{result.model_version}
                    </span>
                  </div>
                  <p className={styles.verdictHeadline}>{result.summary_headline}</p>

                  {/* CALIBRATED CONFIDENCE & PROBABILITIES */}
                  <div className={styles.confidenceBlock}>
                    <div className={styles.confidenceHeader}>
                      <span>Calibrated Model Confidence</span>
                      <strong className="mono" style={{ color: meta.accentColor }}>
                        {confPercent}%
                      </strong>
                    </div>
                    <div className={styles.probBars}>
                      {(['SAFE', 'PROMOTIONAL', 'SUSPICIOUS'] as PredictionLabel[]).map((cls) => {
                        const val = result.probabilities[cls] * 100;
                        const fillClass =
                          cls === 'SUSPICIOUS'
                            ? styles.fillSuspicious
                            : cls === 'PROMOTIONAL'
                              ? styles.fillPromo
                              : styles.fillSafe;
                        return (
                          <div key={cls} className={styles.probRow}>
                            <span className={styles.probLabel}>{cls}</span>
                            <div className={styles.probTrack}>
                              <div
                                className={`${styles.probFill} ${fillClass}`}
                                style={{ width: `${Math.max(val, 1.5)}%` }}
                              />
                            </div>
                            <span className={`mono ${styles.probValue}`}>{val.toFixed(1)}%</span>
                          </div>
                        );
                      })}
                    </div>
                  </div>
                </div>

                {/* LANGUAGE ESTIMATE & RUNTIME */}
                <div className={styles.metaStrip}>
                  <div className={styles.metaChip}>
                    <span className={styles.metaChipLabel}>Language (Estimate)</span>
                    <strong className={styles.metaChipValue}>
                      {result.language_estimate.estimated_language}
                    </strong>
                  </div>
                  <div className={styles.metaChip}>
                    <span className={styles.metaChipLabel}>Warning Signals</span>
                    <strong className={styles.metaChipValue}>{result.warning_signal_count}</strong>
                  </div>
                  <div className={styles.metaChip}>
                    <span className={styles.metaChipLabel}>URLs Extracted</span>
                    <strong className={styles.metaChipValue}>{result.extracted_urls.length}</strong>
                  </div>
                  <div className={styles.metaChip}>
                    <span className={styles.metaChipLabel}>Local Inference</span>
                    <strong className={`mono ${styles.metaChipValue}`}>
                      {result.processing_stages.total_ms.toFixed(1)} ms
                    </strong>
                  </div>
                </div>

                {/* WHY THIS RESULT */}
                <div className={styles.detailBlock}>
                  <div className={styles.detailHeader}>
                    <h3>Why this result?</h3>
                    <span className="status-badge status-neutral">
                      {result.explanation_basis === 'ml_and_signals'
                        ? 'ML + Security Signals'
                        : 'ML Text Patterns'}
                    </span>
                  </div>
                  <p className={styles.explanationText}>{result.explanation}</p>
                  <p className={styles.langNote}>{result.language_estimate.note}</p>
                </div>

                {/* DETECTED SECURITY SIGNALS */}
                <div className={styles.detailBlock}>
                  <div className={styles.detailHeader}>
                    <h3>Detected Security Signals</h3>
                    <span className={styles.countTag}>{result.signals.length} signal(s)</span>
                  </div>
                  {result.signals.length === 0 ? (
                    <p className={styles.mutedText}>
                      No explicit rule-based warning keywords or suspicious URL patterns were
                      matched. Classification reflects the trained ML model&apos;s n-gram patterns.
                    </p>
                  ) : (
                    <div className={styles.signalList}>
                      {result.signals.map((sig) => (
                        <div
                          key={sig.id}
                          className={`${styles.signalItem} ${styles[`sev_${sig.severity}`]}`}
                        >
                          <div className={styles.signalTop}>
                            <strong>{sig.title}</strong>
                            <span className={styles.sevBadge}>{sig.severity.toUpperCase()}</span>
                          </div>
                          <p className={styles.signalDesc}>{sig.description}</p>
                          {sig.matched_terms.length > 0 && (
                            <div className={styles.matchedTerms}>
                              {sig.matched_terms.map((term) => (
                                <code key={term} className={`${styles.termPill} bn-text`}>
                                  {term}
                                </code>
                              ))}
                            </div>
                          )}
                        </div>
                      ))}
                    </div>
                  )}
                </div>

                {/* OFFLINE URL INSPECTOR */}
                {result.extracted_urls.length > 0 && (
                  <div className={styles.detailBlock}>
                    <div className={styles.detailHeader}>
                      <h3 className={styles.inlineTitle}>
                        <LinkInspectIcon size={16} />
                        <span>Offline URL Pattern Inspector</span>
                      </h3>
                      <span className="status-badge status-neutral">NEVER VISITED</span>
                    </div>
                    <div className={styles.urlList}>
                      {result.extracted_urls.map((urlItem) => (
                        <div key={urlItem.raw_url} className={styles.urlCard}>
                          <div className={styles.urlHeader}>
                            <code className={styles.urlRaw}>{urlItem.raw_url}</code>
                            <span
                              className={`status-badge ${
                                urlItem.pattern_risk === 'elevated'
                                  ? 'status-suspicious'
                                  : urlItem.pattern_risk === 'caution'
                                    ? 'status-promotional'
                                    : 'status-safe'
                              }`}
                            >
                              {urlItem.pattern_risk.toUpperCase()} PATTERN
                            </span>
                          </div>
                          <div className={styles.urlMeta}>
                            <span>
                              Domain: <strong className="mono">{urlItem.domain}</strong>
                            </span>
                            <span>
                              Scheme: <strong className="mono">{urlItem.scheme}</strong>
                            </span>
                            <span>
                              Shortened: <strong>{urlItem.is_shortened ? 'Yes' : 'No'}</strong>
                            </span>
                            <span>
                              Raw IP: <strong>{urlItem.is_raw_ip ? 'Yes' : 'No'}</strong>
                            </span>
                          </div>
                          {urlItem.indicators.length > 0 && (
                            <ul className={styles.urlIndicatorList}>
                              {urlItem.indicators.map((ind) => (
                                <li key={ind.code}>
                                  <strong>{ind.label}:</strong> {ind.detail}
                                </li>
                              ))}
                            </ul>
                          )}
                          <p className={styles.urlDisclaimer}>{urlItem.disclaimer}</p>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* SAFETY NOTE & RECOMMENDATIONS */}
                <div className={styles.detailBlock}>
                  <h3>Safety Guidance</h3>
                  <p className={styles.safetyNote}>{result.safety_note}</p>
                  <ul className={styles.actionList}>
                    {result.recommended_actions.map((action) => (
                      <li key={action}>{action}</li>
                    ))}
                  </ul>
                </div>

                {/* DISCLAIMER */}
                <div className="disclaimer-bar">
                  <InfoCircleIcon size={16} />
                  <span>{result.disclaimer}</span>
                </div>
              </div>
            );
          })()
        )}
      </section>
    </div>
  );
};
