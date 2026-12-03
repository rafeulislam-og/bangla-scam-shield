import React from 'react';
import { ScannerPanel } from '../components/ScannerPanel';
import styles from './ScanMessagePage.module.css';

export const ScanMessagePage: React.FC = () => {
  return (
    <div className="container page-enter">
      <div className="page-header">
        <span className="eyebrow">REAL-TIME LOCAL ANALYSIS</span>
        <h1 className="page-title">Message Scanner</h1>
        <p className="page-subtitle">
          Analyze Bangla, Banglish, English, or code-mixed SMS, WhatsApp messages, and email
          snippets using our locally trained ML model, rule-based warning signals, and offline URL
          inspector.
        </p>
      </div>

      <ScannerPanel />

      <section className={styles.legendGrid} aria-label="Classification category guide">
        <article className={`cyber-card ${styles.legendCard}`}>
          <span className="status-badge status-safe">SAFE / NORMAL</span>
          <p>
            Ordinary personal, transactional, or informational messages without strong scam or
            promotional characteristics. Never treated as 100% guaranteed safe.
          </p>
        </article>
        <article className={`cyber-card ${styles.legendCard}`}>
          <span className="status-badge status-promotional">PROMOTIONAL</span>
          <p>
            Commercial offers, telecom packs, seasonal discounts, or marketing blasts. Always
            verify the sender and avoid unfamiliar links in unsolicited promotions.
          </p>
        </article>
        <article className={`cyber-card ${styles.legendCard}`}>
          <span className="status-badge status-suspicious">SUSPICIOUS / POSSIBLE SCAM</span>
          <p>
            Messages exhibiting phishing, credential harvesting (OTP/PIN), urgency threats, fake
            lottery bait, advance-fee demands, or suspicious URL structures.
          </p>
        </article>
      </section>
    </div>
  );
};
