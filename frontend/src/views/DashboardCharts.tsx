import React from 'react';
import { TrendingUp, TrendingDown, AlertTriangle, CheckCircle2, Clock, Users } from 'lucide-react';
import { IncidentChart, DeploymentChart, TelemetryChart } from '../components/Chart';

export const DashboardCharts: React.FC = () => (
  <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
    {/* Row 1: KPI Metrics with Glaze Cards */}
    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '24px' }}>
      <div className="glass" style={{ padding: '16px', position: 'relative' }}>
        <div style={{ position: 'absolute', top: '-8px', right: '-8px', width: '40px', height: '40px', background: 'var(--accent-primary)', opacity: 0.1, borderRadius: '50%' }} />
        <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '8px' }}>
          <AlertTriangle size={16} style={{ color: 'var(--accent-primary)' }} />
          <span style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>Active Incidents</span>
        </div>
        <h3 style={{ fontSize: '1.5rem', fontWeight: 700 }}>1</h3>
        <p style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', marginTop: '4px' }}>Durable incident from Prometheus</p>
      </div>
      <div className="glass" style={{ padding: '16px', position: 'relative' }}>
        <div style={{ position: 'absolute', top: '-8px', right: '-8px', width: '40px', height: '40px', background: 'var(--success)', opacity: 0.1, borderRadius: '50%' }} />
        <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '8px' }}>
          <CheckCircle2 size={16} style={{ color: 'var(--success)' }} />
          <span style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>Backend Tests</span>
        </div>
        <h3 style={{ fontSize: '1.5rem', fontWeight: 700 }}>16/16</h3>
        <p style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', marginTop: '4px' }}>All tests passed + Ruff</p>
      </div>
      <div className="glass" style={{ padding: '16px', position: 'relative' }}>
        <div style={{ position: 'absolute', top: '-8px', right: '-8px', width: '40px', height: '40px', background: 'var(--cat-ai)', opacity: 0.1, borderRadius: '50%' }} />
        <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '8px' }}>
          <TrendingUp size={16} style={{ color: 'var(--cat-ai)' }} />
          <span style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>Runbooks</span>
        </div>
        <h3 style={{ fontSize: '1.5rem', fontWeight: 700 }}>5</h3>
        <p style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', marginTop: '4px' }}>Available troubleshooting guides</p>
      </div>
      <div className="glass" style={{ padding: '16px', position: 'relative' }}>
        <div style={{ position: 'absolute', top: '-8px', right: '-8px', width: '40px', height: '40px', background: 'var(--cat-infra)', opacity: 0.1, borderRadius: '50%' }} />
        <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '8px' }}>
          <Users size={16} style={{ color: 'var(--cat-infra)' }} />
          <span style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>MCP Tools</span>
        </div>
        <h3 style={{ fontSize: '1.5rem', fontWeight: 700 }}>11</h3>
        <p style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', marginTop: '4px' }}>Read-only tools deployed</p>
      </div>
    </div>

    {/* Row 2: Hero Investigation with Charts */}
    <div className="glass" style={{ padding: '24px' }}>
      <h3 style={{ fontSize: '1.1rem', fontWeight: 700, marginBottom: '16px' }}>Incident Timeline & Correlation</h3>
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '24px' }}>
        <IncidentChart />
        <DeploymentChart />
      </div>
    </div>

    {/* Row 3: Additional Charts */}
    <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '24px' }}>
      <TelemetryChart />
      <div className="glass" style={{ padding: '24px', display: 'flex', flexDirection: 'column', gap: '16px' }}>
        <h4 style={{ fontSize: '1rem', fontWeight: 600 }}>Recent Deployments</h4>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '12px', padding: '12px', background: 'rgba(255, 255, 255, 0.05)', borderRadius: '8px' }}>
            <Clock size={16} style={{ color: 'var(--text-secondary)' }} />
            <div style={{ flex: 1 }}>
              <div style={{ fontSize: '0.875rem', fontWeight: 600 }}>Payment Service</div>
              <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>2h ago · 8m deployment</div>
            </div>
            <div style={{ fontSize: '0.75rem', color: 'var(--success)' }}>✓ Live</div>
          </div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '12px', padding: '12px', background: 'rgba(255, 255, 255, 0.05)', borderRadius: '8px' }}>
            <Clock size={16} style={{ color: 'var(--text-secondary)' }} />
            <div style={{ flex: 1 }}>
              <div style={{ fontSize: '0.875rem', fontWeight: 600 }}>Auth Service</div>
              <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>4h ago · 6m deployment</div>
            </div>
            <div style={{ fontSize: '0.75rem', color: 'var(--success)' }}>✓ Live</div>
          </div>
        </div>
      </div>
    </div>
  </div>
);
