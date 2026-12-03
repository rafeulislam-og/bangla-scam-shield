import React from 'react';
import styles from './ShieldRadarIllustration.module.css';

export const ShieldRadarIllustration: React.FC = () => {
  return (
    <div className={styles.wrapper} aria-hidden="true">
      <svg viewBox="0 0 360 320" fill="none" className={styles.svg}>
        <defs>
          <radialGradient id="radarGlow" cx="50%" cy="50%" r="50%">
            <stop offset="0%" stopColor="#FF2638" stopOpacity="0.22" />
            <stop offset="65%" stopColor="#A80018" stopOpacity="0.06" />
            <stop offset="100%" stopColor="#08090D" stopOpacity="0" />
          </radialGradient>
          <linearGradient id="heroShieldGrad" x1="110" y1="42" x2="250" y2="275" gradientUnits="userSpaceOnUse">
            <stop offset="0%" stopColor="#1D2536" />
            <stop offset="100%" stopColor="#0B0E15" />
          </linearGradient>
          <linearGradient id="heroShieldEdge" x1="180" y1="42" x2="180" y2="275" gradientUnits="userSpaceOnUse">
            <stop offset="0%" stopColor="#F5F6FA" stopOpacity="0.88" />
            <stop offset="48%" stopColor="#FF2638" stopOpacity="0.92" />
            <stop offset="100%" stopColor="#A80018" />
          </linearGradient>
          <linearGradient id="radarLaser" x1="92" y1="155" x2="268" y2="155" gradientUnits="userSpaceOnUse">
            <stop offset="0%" stopColor="#FF2638" stopOpacity="0" />
            <stop offset="50%" stopColor="#FF2638" stopOpacity="1" />
            <stop offset="100%" stopColor="#FF2638" stopOpacity="0" />
          </linearGradient>
        </defs>

        {/* Ambient red glow */}
        <circle cx="180" cy="160" r="142" fill="url(#radarGlow)" />

        {/* Concentric cyber radar rings */}
        <circle cx="180" cy="160" r="132" stroke="rgba(245,246,250,0.07)" strokeDasharray="4 6" />
        <circle cx="180" cy="160" r="98" stroke="rgba(255,38,56,0.16)" strokeWidth="1.2" className={styles.ringPulse} />
        <circle cx="180" cy="160" r="64" stroke="rgba(245,246,250,0.08)" />

        {/* Subtle geometric telemetry axes */}
        <path d="M180 18V302M38 160H322" stroke="rgba(245,246,250,0.05)" strokeWidth="1" />

        {/* Main Shield */}
        <path
          d="M180 42L264 73V154C264 214 226 254 180 275C134 254 96 214 96 154V73L180 42Z"
          fill="url(#heroShieldGrad)"
          stroke="url(#heroShieldEdge)"
          strokeWidth="2.4"
        />
        <path
          d="M180 58L249 83.5V152.5C249 204 217 238 180 256C143 238 111 204 111 152.5V83.5L180 58Z"
          stroke="rgba(245,246,250,0.11)"
          strokeWidth="1"
        />

        {/* Integrated SMS / Message Core */}
        <path
          d="M132 114H228C233 114 237 118 237 123V174C237 179 233 183 228 183H169L142 206V183H132C127 183 123 179 123 174V123C123 118 127 114 132 114Z"
          fill="#0D111A"
          stroke="#F5F6FA"
          strokeWidth="2"
          strokeLinejoin="round"
        />

        {/* Message content bars */}
        <rect x="142" y="132" width="52" height="6" rx="3" fill="#F5F6FA" opacity="0.92" />
        <rect x="142" y="148" width="76" height="5" rx="2.5" fill="#9BA3B4" opacity="0.7" />
        <rect x="142" y="162" width="44" height="5" rx="2.5" fill="#FF2638" opacity="0.88" />
        <circle cx="215" cy="135" r="4" fill="#36C98F" />

        {/* Animated crimson scanning beam */}
        <g className={styles.beamGroup}>
          <rect x="92" y="152" width="176" height="3.2" rx="1.6" fill="url(#radarLaser)" />
          <rect x="108" y="146" width="144" height="15" fill="#FF2638" opacity="0.09" />
        </g>

        {/* Apex crimson diamond */}
        <path d="M180 76L187 83L180 90L173 83L180 76Z" fill="#FF2638" />

        {/* Floating telemetry callouts */}
        <g>
          <rect x="14" y="66" width="96" height="30" rx="7" fill="#141923" stroke="rgba(245,246,250,0.12)" />
          <circle cx="28" cy="81" r="3.5" fill="#36C98F" />
          <text x="38" y="85" fill="#F5F6FA" fontSize="10" fontWeight="700" fontFamily="Inter, sans-serif">LOCAL ML</text>
        </g>

        <g>
          <rect x="250" y="218" width="98" height="30" rx="7" fill="#141923" stroke="rgba(255,38,56,0.34)" />
          <circle cx="264" cy="233" r="3.5" fill="#FF2638" />
          <text x="274" y="237" fill="#F5F6FA" fontSize="10" fontWeight="700" fontFamily="Inter, sans-serif">3-CLASS NLP</text>
        </g>
      </svg>
    </div>
  );
};
