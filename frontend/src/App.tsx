import React from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { ThemeProvider } from './context/ThemeContext';
import { AuthProvider } from './context/AuthContext';
import { Sidebar } from './components/Sidebar';
import { TopBar } from './components/TopBar';
import { Overview } from './views/Overview.tsx';
import { Incidents } from './views/Incidents';
import { IncidentDetail } from './views/IncidentDetail';
import { Investigations } from './views/Investigations';
import { MCP } from './views/MCP';
import { Remediation } from './views/Remediation';
import { Topology } from './views/Topology';
import { Settings } from './views/Settings';

export const App: React.FC = () => {
  return (
    <ThemeProvider>
      <AuthProvider>
        <BrowserRouter>
          <div style={{ display: 'flex', height: '100vh', background: 'var(--bg-color)' }}>
            {/* Sidebar */}
            <Sidebar />
            <div style={{ flex: 1, display: 'flex', flexDirection: 'column' }}>
              {/* Top Bar */}
              <TopBar />
              {/* Main Content */}
              <main style={{ flex: 1, overflowY: 'auto', padding: '24px' }}>
                <Routes>
                  <Route path="/" element={<Overview />} />
                  <Route path="/incidents" element={<Incidents />} />
                  <Route path="/incidents/:id" element={<IncidentDetail />} />
                  <Route path="/investigations" element={<Investigations />} />
                  <Route path="/mcp" element={<MCP />} />
                  <Route path="/remediation" element={<Remediation />} />
                  <Route path="/topology" element={<Topology />} />
                  <Route path="/settings" element={<Settings />} />
                  <Route path="*" element={<div>Page not found</div>} />
                </Routes>
              </main>
            </div>
          </div>
        </BrowserRouter>
      </AuthProvider>
    </ThemeProvider>
  );
};

export default App;