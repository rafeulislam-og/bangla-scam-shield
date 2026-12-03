import React from 'react';
import styles from './BrandLogo.module.css';

interface BrandLogoProps {
  variant?: 'full' | 'compact' | 'icon';
  theme?: 'dark' | 'light';
  animated?: boolean;
  size?: 'sm' | 'md' | 'lg';
}

export const BrandLogo: React.FC<BrandLogoProps> = ({
  variant = 'full',
  theme = 'dark',
  animated = true,
  size = 'md',
}) => {
  const iconDim = size === 'sm' ? 32 : size === 'lg' ? 54 : 40;
  const uid = React.useId().replace(/:/g, '');
  const isLight = theme === 'light';

  const shieldFillStart = isLight ? '#FFFFFF' : '#1C2434';
  const shieldFillEnd = isLight ? '#ECEFF5' : '#090B10';
  const bubbleFill = isLight ? '#FFFFFF' : '#0E121B';
  const bubbleStroke = isLight ? '#10131A' : '#F5F6FA';
  const barPrimary = isLight ? '#10131A' : '#F5F6FA';
  const barSecondary = isLight ? '#5B6478' : '#9BA3B4';
  const innerLine = isLight ? '#D4DAE6' : '#263147';
  const strokeTop = isLight ? '#10131A' : '#F5F6FA';

  return (
    <span
      className={`${styles.logoRoot} ${isLight ? styles.light : styles.dark} ${styles[size]}`}
      aria-label="Bangla Scam Shield"
    >
      <svg
        width={iconDim}
        height={iconDim}
        viewBox="0 0 64 64"
        fill="none"
        className={styles.shieldMark}
        aria-hidden="true"
      >
        <defs>
          <linearGradient id={`bg-${uid}`} x1="8" y1="4" x2="56" y2="60" gradientUnits="userSpaceOnUse">
            <stop offset="0%" stopColor={shieldFillStart} />
            <stop offset="100%" stopColor={shieldFillEnd} />
          </linearGradient>
          <linearGradient id={`edge-${uid}`} x1="32" y1="4" x2="32" y2="60" gradientUnits="userSpaceOnUse">
            <stop offset="0%" stopColor={strokeTop} stopOpacity="0.92" />
            <stop offset="52%" stopColor="#FF2638" stopOpacity="0.9" />
            <stop offset="100%" stopColor="#A80018" />
          </linearGradient>
          <linearGradient id={`beam-${uid}`} x1="12" y1="30" x2="52" y2="30" gradientUnits="userSpaceOnUse">
            <stop offset="0%" stopColor="#FF2638" stopOpacity="0" />
            <stop offset="50%" stopColor="#FF2638" stopOpacity="1" />
            <stop offset="100%" stopColor="#FF2638" stopOpacity="0" />
          </linearGradient>
        </defs>

        {/* Geometric outer shield silhouette */}
        <path
          d="M32 4L55 12.5V29.5C55 44.2 44.8 54.4 32 60C19.2 54.4 9 44.2 9 29.5V12.5L32 4Z"
          fill={`url(#bg-${uid})`}
          stroke={`url(#edge-${uid})`}
          strokeWidth="2.3"
        />
        {/* Inner structural bevel */}
        <path
          d="M32 9.8L49.4 16.2V29.2C49.4 40.7 41.4 49 32 53.7C22.6 49 14.6 40.7 14.6 29.2V16.2L32 9.8Z"
          stroke={innerLine}
          strokeWidth="1"
        />
        {/* Integrated speech / SMS bubble */}
        <path
          d="M21 21.5H43C44.4 21.5 45.5 22.6 45.5 24V34.5C45.5 35.9 44.4 37 43 37H29.5L23.2 42.4V37H21C19.6 37 18.5 35.9 18.5 34.5V24C18.5 22.6 19.6 21.5 21 21.5Z"
          fill={bubbleFill}
          stroke={bubbleStroke}
          strokeWidth="1.9"
          strokeLinejoin="round"
        />
        {/* Message bars */}
        <rect x="24" y="26" width="10.5" height="2.2" rx="1.1" fill={barPrimary} />
        <rect x="24" y="31" width="15.5" height="2.2" rx="1.1" fill={barSecondary} />
        {/* Animated crimson scanning beam */}
        <rect
          x="13"
          y="28.6"
          width="38"
          height="2.4"
          rx="1.2"
          fill={`url(#beam-${uid})`}
          className={animated ? styles.scanBeam : undefined}
        />
        {/* Precision top diamond reticle */}
        <path d="M32 13L35 16L32 19L29 16L32 13Z" fill="#FF2638" />
      </svg>

      {variant !== 'icon' && (
        <span className={styles.wordmark}>
          <span className={styles.titleRow}>
            <span>BANGLA SCAM </span>
            <span className={styles.crimsonText}>SHIELD</span>
          </span>
          {variant === 'full' && (
            <span className={styles.tagline}>SPOT THE TRAP. BEFORE YOU TAP.</span>
          )}
        </span>
      )}
    </span>
  );
};
