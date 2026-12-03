import React, { useEffect, useState } from 'react';
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { Layout } from './components/Layout';
import { AboutPage } from './pages/AboutPage';
import { BatchScanPage } from './pages/BatchScanPage';
import { HowItWorksPage } from './pages/HowItWorksPage';
import { ModelLabPage } from './pages/ModelLabPage';
import { OverviewPage } from './pages/OverviewPage';
import { ScanMessagePage } from './pages/ScanMessagePage';
import { fetchHealth, fetchModelInfo } from './services/api';
import type { HealthResponse, ModelMetadata } from './types/api';

export const AppRoutes: React.FC = () => {
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [modelInfo, setModelInfo] = useState<ModelMetadata | null>(null);
  const [loading, setLoading] = useState(true);
  const [modelError, setModelError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    const loadStatus = async () => {
      try {
        const [hRes, mRes] = await Promise.allSettled([fetchHealth(), fetchModelInfo()]);
        if (!active) return;

        if (hRes.status === 'fulfilled') {
          setHealth(hRes.value);
        }
        if (mRes.status === 'fulfilled') {
          setModelInfo(mRes.value);
          setModelError(null);
        } else {
          setModelError(
            mRes.reason instanceof Error
              ? mRes.reason.message
              : 'Could not load model evaluation metadata.',
          );
        }
      } finally {
        if (active) setLoading(false);
      }
    };
    void loadStatus();
    return () => {
      active = false;
    };
  }, []);

  return (
    <Layout health={health} healthLoading={loading}>
      <Routes>
        <Route
          path="/"
          element={<OverviewPage health={health} modelInfo={modelInfo} loading={loading} />}
        />
        <Route path="/scan" element={<ScanMessagePage />} />
        <Route path="/batch" element={<BatchScanPage />} />
        <Route
          path="/model-lab"
          element={<ModelLabPage modelInfo={modelInfo} loading={loading} error={modelError} />}
        />
        <Route path="/how-it-works" element={<HowItWorksPage />} />
        <Route path="/about" element={<AboutPage />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </Layout>
  );
};

export const App: React.FC = () => (
  <BrowserRouter>
    <AppRoutes />
  </BrowserRouter>
);

export default App;
