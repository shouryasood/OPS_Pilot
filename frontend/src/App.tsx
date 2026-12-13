import React from 'react';
import { Routes, Route } from 'react-router-dom';
import { Sidebar } from './components/Sidebar';
import { AuthProvider } from './context/AuthContext';
import { useTheme } from './context/ThemeContext';

const AppContent: React.FC = () => {
  const { theme, toggleTheme } = useTheme();

  return (
    <div style={{ display: 'flex' }}>
      <Sidebar />
      <main className="main-content">
        <header style={{ display: 'flex', justifyContent: 'space-between', paddingBottom: 24 }}>
          <h2>Incident Dashboard</h2>
          <button onClick={toggleTheme} className="glass" style={{ padding: '8px 16px' }}>
            Toggle {theme === 'dark' ? 'Light' : 'Dark'} Mode
          </button>
        </header>
        <Routes>
          <Route path="/" element={<div>Overview Bento Dashboard (Work in Progress)</div>} />
          <Route path="/incidents" element={<div>Incidents & Lifecycle (Work in Progress)</div>} />
          <Route path="/runbooks" element={<div>Runbooks & Deploys (Work in Progress)</div>} />
          <Route path="/mcp" element={<div>MCP & Tool Registry (Work in Progress)</div>} />
          <Route path="/remediation" element={<div>Remediation & Approvals (Work in Progress)</div>} />
          <Route path="/topology" element={<div>Topology & Readiness (Work in Progress)</div>} />
        </Routes>
      </main>
    </div>
  );
};

const App: React.FC = () => (
  <AuthProvider>
    <AppContent />
  </AuthProvider>
);

export default App;
