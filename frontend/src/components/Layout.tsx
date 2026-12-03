import React, { useState } from 'react';
import { NavLink, Link } from 'react-router-dom';
import type { HealthResponse } from '../types/api';
import { BrandLogo } from './BrandLogo';
import { CloseIcon, LockOfflineIcon, MenuIcon } from './Icons';
import styles from './Layout.module.css';

interface LayoutProps {
  health: HealthResponse | null;
  healthLoading: boolean;
  children: React.ReactNode;
}

const NAV_ITEMS = [
  { to: '/', label: 'OVERVIEW', end: true },
  { to: '/scan', label: 'SCAN MESSAGE', end: false },
  { to: '/batch', label: 'BATCH SCAN', end: false },
  { to: '/model-lab', label: 'MODEL LAB', end: false },
  { to: '/how-it-works', label: 'HOW IT WORKS', end: false },
  { to: '/about', label: 'ABOUT', end: false },
];

export const Layout: React.FC<LayoutProps> = ({ health, healthLoading, children }) => {
  const [menuOpen, setMenuOpen] = useState(false);

  const modelReady = Boolean(health?.model_loaded);

  return (
    <div className={styles.shell}>
      <header className={styles.header}>
        <div className={`container ${styles.headerInner}`}>
          <Link to="/" className={styles.brandLink} onClick={() => setMenuOpen(false)}>
            <BrandLogo variant="compact" size="sm" animated />
          </Link>

          <nav className={styles.desktopNav} aria-label="Main navigation">
            {NAV_ITEMS.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                end={item.end}
                className={({ isActive }) =>
                  `${styles.navLink} ${isActive ? styles.navLinkActive : ''}`
                }
              >
                {item.label}
              </NavLink>
            ))}
          </nav>

          <div className={styles.headerRight}>
            <div
              className={`${styles.statusPill} ${
                modelReady ? styles.statusOnline : styles.statusOffline
              }`}
              title={
                modelReady
                  ? `Local model active: ${health?.model_name ?? 'Scikit-learn'}`
                  : 'Checking local backend status'
              }
            >
              <span className={styles.statusDot} />
              <span className={styles.statusText}>
                {healthLoading
                  ? 'CHECKING MODEL'
                  : modelReady
                    ? 'LOCAL ML READY'
                    : 'MODEL OFFLINE'}
              </span>
            </div>

            <button
              type="button"
              className={styles.menuButton}
              aria-label={menuOpen ? 'Close menu' : 'Open navigation menu'}
              aria-expanded={menuOpen}
              onClick={() => setMenuOpen((prev) => !prev)}
            >
              {menuOpen ? <CloseIcon size={22} /> : <MenuIcon size={22} />}
            </button>
          </div>
        </div>

        {menuOpen && (
          <nav className={styles.mobileNav} aria-label="Mobile navigation">
            <div className="container">
              <div className={styles.mobileNavList}>
                {NAV_ITEMS.map((item) => (
                  <NavLink
                    key={item.to}
                    to={item.to}
                    end={item.end}
                    onClick={() => setMenuOpen(false)}
                    className={({ isActive }) =>
                      `${styles.mobileNavLink} ${isActive ? styles.mobileNavLinkActive : ''}`
                    }
                  >
                    {item.label}
                  </NavLink>
                ))}
              </div>
            </div>
          </nav>
        )}
      </header>

      <main className={styles.main}>{children}</main>

      <footer className={styles.footer}>
        <div className={`container ${styles.footerInner}`}>
          <div className={styles.footerTop}>
            <div className={styles.footerBrand}>
              <BrandLogo variant="full" size="sm" animated={false} />
              <p className={styles.footerDesc}>
                Local Machine Learning platform for analyzing Bangla, Banglish, English, and
                code-mixed messages. Zero third-party AI APIs. Zero raw message storage.
              </p>
            </div>

            <div className={styles.footerLinksCol}>
              <span className={styles.footerHeading}>PLATFORM</span>
              <div className={styles.footerLinks}>
                {NAV_ITEMS.map((item) => (
                  <Link key={item.to} to={item.to} className={styles.footerLink}>
                    {item.label}
                  </Link>
                ))}
              </div>
            </div>

            <div className={styles.footerTrust}>
              <span className={styles.footerHeading}>RUNTIME GUARANTEES</span>
              <div className={styles.trustBadge}>
                <LockOfflineIcon size={15} />
                <span>Offline Local Scikit-learn Inference</span>
              </div>
              <p className={styles.trustNote}>
                Automated risk assessment for educational and informational purposes. Always verify
                suspicious messages through official channels.
              </p>
            </div>
          </div>

          <div className={styles.footerBottom}>
            <span className={styles.footerMeta}>
              BANGLA SCAM SHIELD &middot; SPOT THE TRAP. BEFORE YOU TAP.
            </span>
            <span className={styles.developerCredit}>
              <strong>Developed by RAFEUL</strong>
            </span>
          </div>
        </div>
      </footer>
    </div>
  );
};
