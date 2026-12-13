import React from 'react';
import { useNavigate } from 'react-router-dom';
import { TrendingUp, TrendingDown, AlertTriangle, CheckCircle2, Clock, Users, BarChart, LineChart, AreaChart, Database, GitBranch, Package, Activity, Cpu, BookOpen, ShieldCheck, Sliders } from 'lucide-react';
import { DashboardCharts } from './DashboardCharts';
import { IncidentCard } from '../components/IncidentCard';
import { SEED_INCIDENTS } from '../api/seedData';

const KpiCard: React.FC<{ title: string; value: string; subtitle: string; icon: React.ElementType; color: string }> = ({ title, value, subtitle, icon: Icon, color }) => (
  <div className='glass' style={{ padding: '20px', position: 'relative', overflow: 'hidden' }}>
    <div style={{ position: 'absolute', top: '-10px', right: '-10px', width: '60px', height: '60px', background: color, opacity: 0.1, borderRadius: '50%' }} />
    <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '12px' }}>
      <span style={{ fontSize: '0.875rem', color: 'var(--text-secondary)', fontWeight: 500 }}>{title}</span>
      <Icon size={18} style={{ color }} />
    </div>
    <h3 style={{ fontSize: '1.75rem', fontWeight: 700, marginBottom: '4px' }}>{value}</h3>
    <p style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>{subtitle}</p>
  </div>
);

const FeatureTile: React.FC<{ title: string; subtitle: string; to: string; color: string; description?: string; icon: React.ElementType }> = ({ title, subtitle, to, color, description, icon: Icon }) => {
  const navigate = useNavigate();
  return (
    <div className='glass' onClick={() => navigate(to)} style={{ padding: '20px', cursor: 'pointer', display: 'flex', gap: '16px', alignItems: 'center', minHeight: '80px' }}>
      <div style={{ padding: '12px', borderRadius: '12px', background: color + '15' }}>
        <Icon size={24} color={color} />
      </div>
      <div style={{ flex: 1 }}>
        <h4 style={{ fontSize: '1rem', fontWeight: 600, marginBottom: '4px' }}>{title}</h4>
        <p style={{ fontSize: '0.875rem', color: 'var(--text-secondary)', marginBottom: '4px' }}>{subtitle}</p>
        {description && (
          <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)', fontStyle: 'italic' }}>{description}</p>
        )}
      </div>
    </div>
  );
};

export const Overview: React.FC = () => {
  const activeIncident = SEED_INCIDENTS[0];

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '24px' }}>
        <KpiCard title='Active Incidents' value='1' subtitle='Durable incident from Prometheus alert' icon={AlertTriangle} color='var(--accent-primary)' />
        <KpiCard title='Backend Tests' value='16/16' subtitle='All backend tests & Ruff passed' icon={CheckCircle2} color='var(--success)' />
        <KpiCard title='Runbooks' value='5' subtitle='Available troubleshooting guides' icon={TrendingUp} color='var(--cat-ai)' />
        <KpiCard title='MCP Tools' value='11' subtitle='Read-only tools deployed' icon={Database} color='var(--cat-infra)' />
      </div>

      <div className='glass' style={{ padding: '24px' }}>
        <h3 style={{ fontSize: '1.1rem', fontWeight: 700, marginBottom: '12px' }}>Hero Investigation: {activeIncident.title}</h3>
        <p style={{ fontSize: '0.875rem', color: 'var(--text-secondary)', marginBottom: '16px' }}>{activeIncident.description}</p>
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
          <div className='glass' style={{ padding: '16px', background: 'rgba(123, 31, 162, 0.05)' }}>
            <h4 style={{ fontSize: '0.75rem', color: 'var(--cat-ai)', marginBottom: '6px', fontWeight: 700 }}>Top Hypothesis (87% Confidence)</h4>
            <p style={{ fontSize: '0.875rem' }}>{activeIncident.hypotheses[0].summary}</p>
          </div>
          <div className='glass' style={{ padding: '16px', background: 'rgba(211, 47, 47, 0.05)' }}>
            <h4 style={{ fontSize: '0.75rem', color: 'var(--cat-safety)', marginBottom: '6px', fontWeight: 700 }}>Remediation Gate</h4>
            <p style={{ fontSize: '0.875rem' }}>Human approval required before execution.</p>
          </div>
        </div>
      </div>

      <DashboardCharts />

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '24px' }}>
        <FeatureTile title='Incidents & Lifecycle' subtitle='View and manage all incidents' to='/incidents' color='var(--cat-people)' icon={Activity} />
        <FeatureTile title='Runbooks & Investigations' subtitle='Evidence, hypotheses, and guides' to='/investigations' color='var(--cat-ai)' icon={BookOpen} />
        <FeatureTile title='Remediation & Approvals' subtitle='Review and approve actions' to='/remediation' color='var(--cat-safety)' icon={ShieldCheck} />
        <FeatureTile title='Topology & Readiness' subtitle='Cluster and state' to='/topology' color='var(--cat-infra)' icon={Cpu} />
        <FeatureTile title='Observability Stack' subtitle='Metrics, logs, alerts' to='/observability' color='var(--cat-observability)' icon={BarChart} />
        <FeatureTile title='MCP & Tools' subtitle='Read-only Kubernetes tools' to='/mcp' color='var(--cat-infra)' icon={Package} />
        <FeatureTile title='Deployments' subtitle='Recent activity' to='/deployments' color='var(--cat-data)' icon={GitBranch} />
        <FeatureTile title='Settings' subtitle='Configure dashboard' to='/settings' icon={Sliders} color='var(--text-secondary)' />
      </div>
    </div>
  );
};

