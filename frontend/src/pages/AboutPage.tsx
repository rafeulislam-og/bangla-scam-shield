import React from 'react';
import { BrandLogo } from '../components/BrandLogo';
import { InfoCircleIcon, LockOfflineIcon } from '../components/Icons';
import styles from './AboutPage.module.css';

const TECH_STACK = [
  { group: 'Machine Learning & NLP', items: 'Python 3.12, Scikit-learn, Pandas, NumPy, Joblib, Bengali-Aware TF-IDF, Sigmoid Calibration' },
  { group: 'Local Backend API', items: 'FastAPI, Pydantic v2, Uvicorn, Safe In-Memory CSV Processing, Offline URL Parser' },
  { group: 'Frontend Application', items: 'React 18, TypeScript, Vite, CSS Modules, Local Inter & Noto Sans Bengali Fonts' },
  { group: 'Quality & Testing', items: 'Pytest, FastAPI TestClient, Vitest, React Testing Library, Held-Out Leakage Checks' },
];

export const AboutPage: React.FC = () => {
  return (
    <div className="container page-enter">
      <div className="page-header">
        <span className="eyebrow">PROJECT MISSION &amp; ENGINEERING</span>
        <h1 className="page-title">About Bangla Scam Shield</h1>
        <p className="page-subtitle">
          A flagship local Machine Learning and cybersecurity portfolio platform built to protect
          Bangladeshi users from suspicious SMS, phishing attempts, and fraudulent messages.
        </p>
      </div>

      {/* CREDIT HERO CARD */}
      <section className={`cyber-card ${styles.creditBanner}`}>
        <div className={styles.creditLeft}>
          <BrandLogo variant="full" size="md" animated={false} />
          <p className={styles.creditDesc}>
            Designed and engineered from end to end as a genuine offline-capable NLP classification
            system — combining curated public datasets, multi-model validation, calibrated
            probabilities, and transparent security signal analysis.
          </p>
        </div>
        <div className={styles.creditBadgeBox}>
          <span className={styles.creditLabel}>CREATOR &amp; DEVELOPER</span>
          <strong className={styles.creditName}>Developed by RAFEUL</strong>
          <span className={styles.creditSub}>AI / ML &amp; Full-Stack Cybersecurity Portfolio</span>
        </div>
      </section>

      {/* PURPOSE, PRIVACY, LIMITATIONS */}
      <section className={styles.gridTwo}>
        <article className={`cyber-card ${styles.card}`}>
          <h2>Purpose &amp; Approach</h2>
          <p>
            Mobile financial services, telecom offers, and everyday SMS in Bangladesh blend Bangla
            script, Romanized Banglish, and English. Generic English-only spam filters frequently
            miss localized phishing patterns such as fake bKash/Nagad KYC threats, lottery traps,
            and OTP solicitation.
          </p>
          <p>
            Bangla Scam Shield trains real Scikit-learn text classifiers locally on genuine
            labelled Bengali and Banglish datasets — without wrapping OpenAI, Gemini, Claude, or
            any paid third-party AI inference service.
          </p>
        </article>

        <article className={`cyber-card ${styles.card}`}>
          <h2 className={styles.inlineHeading}>
            <LockOfflineIcon size={18} />
            <span>Privacy &amp; Deployment Honesty</span>
          </h2>
          <p>
            When running locally on your computer, submitted messages are processed exclusively by
            your local FastAPI server and local Scikit-learn model artifact. Raw messages are never
            stored to disk, never written to logs, and never sent to third-party AI APIs.
          </p>
          <p>
            <strong>Important note:</strong> If this application is hosted on a remote server in
            the future, messages submitted through the browser will be transmitted to and processed
            by that hosting server. We intentionally avoid false claims such as &ldquo;100%
            private&rdquo; or &ldquo;guaranteed scam detection.&rdquo;
          </p>
        </article>
      </section>

      {/* KNOWN LIMITATIONS & TECH STACK */}
      <section className={styles.gridTwo}>
        <article className={`cyber-card ${styles.card}`}>
          <h2>Known Limitations</h2>
          <ul className={styles.list}>
            <li>
              Automated models can produce both <strong>false positives</strong> (flagging genuine
              messages as suspicious) and <strong>false negatives</strong> (missing novel scam
              scripts).
            </li>
            <li>
              URL inspection checks string and domain patterns offline only; it does not verify
              live website reputation, SSL certificates, or active phishing blacklists.
            </li>
            <li>
              Language identification is a script and Banglish lexicon estimate rather than a full
              neural language classifier.
            </li>
            <li>
              Real-world scam campaigns evolve rapidly and require periodic dataset updates and
              retraining.
            </li>
          </ul>
        </article>

        <article className={`cyber-card ${styles.card}`}>
          <h2>Technology Stack</h2>
          <div className={styles.stackList}>
            {TECH_STACK.map((row) => (
              <div key={row.group} className={styles.stackRow}>
                <strong>{row.group}</strong>
                <span>{row.items}</span>
              </div>
            ))}
          </div>
        </article>
      </section>

      {/* BRAND IDENTITY SHOWCASE (DARK & LIGHT VARIANTS) */}
      <section className={`cyber-card ${styles.brandCard}`}>
        <div className={styles.brandHeader}>
          <span className="eyebrow">ORIGINAL VISUAL IDENTITY</span>
          <h2>Custom Brand Logo System</h2>
          <p>
            Original geometric shield silhouette with integrated message bubble and crimson radar
            scanning beam, created in dark, light, compact, and favicon variants.
          </p>
        </div>
        <div className={styles.brandGrid}>
          <div className={styles.brandDarkBox}>
            <span className={styles.boxTag}>DARK SURFACE VERSION</span>
            <BrandLogo variant="full" theme="dark" size="md" animated={false} />
          </div>
          <div className={styles.brandLightBox}>
            <span className={styles.boxTagLight}>LIGHT SURFACE VERSION</span>
            <BrandLogo variant="full" theme="light" size="md" animated={false} />
          </div>
        </div>
      </section>

      <div className="disclaimer-bar" style={{ marginTop: 24 }}>
        <InfoCircleIcon size={16} />
        <span>
          This tool provides an automated risk assessment for educational and informational
          purposes. It can produce false positives and false negatives. Always verify suspicious
          communication through official channels.
        </span>
      </div>
    </div>
  );
};
