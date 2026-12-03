import React from 'react';
import { Link } from 'react-router-dom';
import { InfoCircleIcon, ScanIcon } from '../components/Icons';
import styles from './HowItWorksPage.module.css';

const PIPELINE_STEPS = [
  {
    num: '01',
    title: 'INPUT',
    tag: 'VALIDATION & PRIVACY',
    desc: 'You paste an SMS, WhatsApp text, email snippet, or upload an in-memory CSV batch (up to 500 rows). Input length and encoding are validated locally without writing raw messages to disk or logs.',
    bullets: [
      'Supports Bangla, Banglish, English, and mixed-language messages',
      'Maximum 4,000 characters per single scan; 5 MB CSV limit',
      'Zero external AI API calls — stays on your local FastAPI backend',
    ],
  },
  {
    num: '02',
    title: 'TEXT PROCESSING',
    tag: 'BENGALI-AWARE NLP',
    desc: 'Text undergoes NFC Unicode normalization so precomposed Bengali characters stay consistent. A Bengali-safe token pattern preserves vowel marks (kar) and hasanta while replacing raw links/phones with semantic tokens.',
    bullets: [
      'Preserves full Bengali words instead of splitting at vowel signs',
      'Converts Bengali numerals (০-৯) consistently for pattern extraction',
      'Runs a heuristic script + Banglish lexicon estimator (clearly marked as an estimate)',
    ],
  },
  {
    num: '03',
    title: 'MACHINE LEARNING',
    tag: 'LOCAL SCIKIT-LEARN',
    desc: 'The processed message is transformed into Word n-grams (1,2) and Character n-grams (2,5) via TF-IDF and scored by our locally trained, sigmoid-calibrated multi-class classifier.',
    bullets: [
      'Word n-grams capture Bangla, Banglish, and English phrases',
      'Character n-grams (2–5) handle spelling variations in Banglish (e.g., bondho/bondo, puruskar/puroshkar)',
      'Outputs calibrated probabilities for SAFE, PROMOTIONAL, and SUSPICIOUS',
    ],
  },
  {
    num: '04',
    title: 'SECURITY SIGNAL ANALYSIS',
    tag: 'SUPPLEMENTARY ENGINE',
    desc: 'Alongside the ML model, a transparent rule-based security engine inspects credential requests, urgency threats, prize bait, payment manipulation, and offline URL structural patterns.',
    bullets: [
      'Detects OTP/PIN requests, account suspension threats, lottery claims, and advance fees',
      'Never flags financial brands (bKash, Nagad, banks) in isolation — context matters',
      'Offline URL inspector flags shorteners, raw IPs, punycode, and lookalikes without visiting links',
    ],
  },
  {
    num: '05',
    title: 'RESULT',
    tag: 'EXPLAINABLE OUTPUT',
    desc: 'The platform presents the predicted class, calibrated confidence breakdown, human-readable "Why this result?" rationale, extracted URL patterns, and actionable safety guidance.',
    bullets: [
      'Clearly states when classification comes from ML n-gram similarity alone vs explicit rule hits',
      'Never claims a message is 100% safe',
      'Includes honest uncertainty disclaimers and verification reminders',
    ],
  },
];

export const HowItWorksPage: React.FC = () => {
  return (
    <div className="container page-enter">
      <div className="page-header">
        <span className="eyebrow">ARCHITECTURE &amp; PIPELINE</span>
        <h1 className="page-title">How Bangla Scam Shield Works</h1>
        <p className="page-subtitle">
          A transparent 5-stage local Machine Learning and cybersecurity analysis workflow — built
          with Scikit-learn and FastAPI, operating offline after setup.
        </p>
      </div>

      {/* CLEAN WORKFLOW FLOW DIAGRAM */}
      <section className={`cyber-card ${styles.diagramCard}`} aria-label="Five-stage pipeline diagram">
        <div className={styles.flowRow}>
          {PIPELINE_STEPS.map((step, index) => (
            <React.Fragment key={step.num}>
              <div className={styles.flowNode}>
                <span className={`mono ${styles.flowNum}`}>{step.num}</span>
                <strong className={styles.flowLabel}>{step.title}</strong>
                <span className={styles.flowTag}>{step.tag}</span>
              </div>
              {index < PIPELINE_STEPS.length - 1 && (
                <div className={styles.flowConnector} aria-hidden="true">
                  <svg width="28" height="16" viewBox="0 0 28 16" fill="none">
                    <path
                      d="M1 8H24M24 8L18 3M24 8L18 13"
                      stroke="#FF2638"
                      strokeWidth="1.8"
                      strokeLinecap="round"
                      strokeLinejoin="round"
                    />
                  </svg>
                </div>
              )}
            </React.Fragment>
          ))}
        </div>
      </section>

      {/* DETAILED STAGE CARDS */}
      <section className={styles.stepsStack}>
        {PIPELINE_STEPS.map((step) => (
          <article key={step.num} className={`cyber-card ${styles.stepCard}`}>
            <div className={styles.stepNumCol}>
              <span className={`mono ${styles.bigNum}`}>{step.num}</span>
              <span className={styles.stepTag}>{step.tag}</span>
            </div>
            <div className={styles.stepBody}>
              <h2>
                {step.num} — {step.title}
              </h2>
              <p>{step.desc}</p>
              <ul>
                {step.bullets.map((b) => (
                  <li key={b}>{b}</li>
                ))}
              </ul>
            </div>
          </article>
        ))}
      </section>

      {/* ML VS RULE ENGINE CLARIFICATION */}
      <section className={styles.dualGrid}>
        <article className={`cyber-card ${styles.infoCard}`}>
          <span className="eyebrow">PRIMARY CLASSIFIER</span>
          <h3>Why Machine Learning Instead of Keywords Alone?</h3>
          <p>
            Scammers frequently misspell words, switch between Bangla script and Banglish, or craft
            new social engineering templates that bypass fixed keyword lists. Combining Word (1,2)
            and Character (2,5) TF-IDF features lets our trained Scikit-learn model generalize
            across writing styles learned from thousands of real labelled messages.
          </p>
        </article>
        <article className={`cyber-card ${styles.infoCard}`}>
          <span className="eyebrow">TRANSPARENCY LAYER</span>
          <h3>Why Add a Supplementary Rule-Based Signal Engine?</h3>
          <p>
            Statistical probabilities alone can feel like a black box. The supplementary signal
            engine surfaces human-readable security cues — such as OTP solicitation, suspension
            threats, advance fees, and raw IP links — so users immediately understand what to watch
            out for.
          </p>
        </article>
      </section>

      <div className={styles.ctaBar}>
        <div className="disclaimer-bar" style={{ flex: 1 }}>
          <InfoCircleIcon size={16} />
          <span>
            Want to inspect actual precision, recall, confusion matrix, and dataset splits? Visit
            the Model Lab.
          </span>
        </div>
        <Link to="/scan" className="btn btn-primary">
          <ScanIcon size={17} />
          <span>Try Message Scanner</span>
        </Link>
      </div>
    </div>
  );
};
