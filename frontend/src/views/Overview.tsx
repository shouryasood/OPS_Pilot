import React from 'react';
import {
  AlertTriangle,
  CheckCircle2,
  BookOpen,
  Settings2,
  ArrowUpRight,
  TrendingUp,
} from 'lucide-react';
import { SEED_INCIDENTS } from '../api/seedData';

const KpiCard: React.FC<{
  title: string;
  value: string | number;
  subtitle: string;
  icon: React.ElementType;
  trend?: string;
  color: string;
}> = ({ title, value, subtitle, icon: Icon, trend, color }) => (
  <div className="glass" style={{ padding: '20px', position: 'relative', overflow: 'hidden' }}>
    <div
      style={{
        position: 'absolute',
        top: '-10px',
        right: '-10px',
        width: '60px',
        height: '60px',
        background: color,
        opacity: 0.1,
        borderRadius: '50%',
      }}
    />
    <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '12px' }}>
      <span style={{ fontSize: '0.875rem', color: 'var(--text-secondary)', fontWeight: 500 }}>
        {title}
      </span>
      <Icon size={18} style={{ color }} />
    </div>
    <div style={{ display: 'flex', alignItems: 'baseline', gap: '8px', marginBottom: '4px' }}>
      <h3 style={{ fontSize: '1.75rem', fontWeight: 700 }}>{value}</h3>
      {trend && (
        <span style={{ fontSize: '0.75rem', color: 'var(--success)', fontWeight: 600, display: 'flex', alignItems: 'center' }}>
          <TrendingUp size={12} style={{ marginRight: '2px' }} /> {trend}
        </span>
      )}
    </div>
    <p style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>{subtitle}</p>
  </div>
);

export const Overview: React.FC = () => {
  const activeIncident = SEED_INCIDENTS[0];

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '24px' }}>
        <KpiCard
          title="Active Incidents"
          value="1"
          subtitle="Durable incident from Prometheus alert"
          icon={AlertTriangle}
          color="var(--accent-primary)"
        />
        <KpiCard
          title="Backend & MCP Tests"
          value="16/16"
          subtitle="All backend tests & Ruff passed"
          icon={CheckCircle2}
          color="var(--success)"
          trend="100%"
        />
        <KpiCard
          title="Runbooks & Deploys"
          value="5 · 2h"
          subtitle="Available troubleshooting guides"
          icon={BookOpen}
          color="var(--cat-ai)"
        />
        <KpiCard
          title="Config / Runtime Checks"
          value="3"
          subtitle="Pending live RBAC & GitHub verification"
          icon={Settings2}
          color="var(--text-secondary)"
        />
      </div>

      <div className="glass" style={{ padding: '24px' }}>
        <h3 style={{ fontSize: '1.1rem', fontWeight: 700, marginBottom: '12px' }}>
          Hero Investigation & Correlation: {activeIncident.title}
        </h3>
        <p style={{ fontSize: '0.875rem', color: 'var(--text-secondary)', marginBottom: '16px' }}>
          {activeIncident.description}
        </p>
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
          <div className="glass" style={{ padding: '16px', background: 'rgba(123, 31, 162, 0.05)' }}>
            <h4 style={{ fontSize: '0.75rem', color: 'var(--cat-ai)', marginBottom: '6px', fontWeight: 700 }}>
              Top Hypothesis (87% Confidence)
            </h4>
            <p style={{ fontSize: '0.875rem' }}>{activeIncident.hypotheses[0].summary}</p>
          </div>
          <div className="glass" style={{ padding: '16px', background: 'rgba(211, 47, 47, 0.05)' }}>
            <h4 style={{ fontSize: '0.75rem', color: 'var(--cat-safety)', marginBottom: '6px', fontWeight: 700 }}>
              Remediation Gate
            </h4>
            <p style={{ fontSize: '0.875rem' }}>Human approval required before execution.</p>
          </div>
        </div>
      </div>
    </div>
  );
};
