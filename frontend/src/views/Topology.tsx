import React from 'react';
import { Server } from 'lucide-react';

export const Topology: React.FC = () => {
  return (
    <div style={{ padding: '24px' }}>
      <h2 style={{ fontSize: '1.5rem', fontWeight: 700, marginBottom: '20px' }}>Topology & Readiness</h2>
      <div className="glass" style={{ padding: '24px', borderRadius: '12px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '16px' }}>
          <Server size={24} style={{ color: 'var(--cat-infra)' }} />
          <h3 style={{ fontSize: '1.1rem', fontWeight: 600 }}>Kind Kubernetes Cluster</h3>
        </div>
        <p style={{ color: 'var(--text-secondary)', marginBottom: '16px' }}>
          Visualizing the local development cluster environment.
        </p>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '16px' }}>
          <div className="glass" style={{ padding: '16px', borderRadius: '8px' }}>
            <h4 style={{ fontWeight: 600, marginBottom: '8px' }}>OpsPilot Backend</h4>
            <span className="badge" style={{ background: 'rgba(16, 185, 129, 0.1)', color: 'var(--success)' }}>Implemented</span>
          </div>
          <div className="glass" style={{ padding: '16px', borderRadius: '8px' }}>
            <h4 style={{ fontWeight: 600, marginBottom: '8px' }}>Monitoring</h4>
            <span className="badge" style={{ background: 'rgba(245, 158, 11, 0.1)', color: 'var(--accent-primary)' }}>Requires Config</span>
          </div>
        </div>
      </div>
    </div>
  );
};
