import React from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, AreaChart, Area } from 'recharts';
// Re-exporting for TypeScript compatibility
export * from 'recharts';
import { TrendingUp, TrendingDown } from 'lucide-react';

// Mock data for demonstration
const incidentData = [
  { time: '12:00', incidents: 0, alerts: 0 },
  { time: '12:30', incidents: 1, alerts: 3 },
  { time: '13:00', incidents: 1, alerts: 3 },
  { time: '13:30', incidents: 1, alerts: 3 },
  { time: '14:00', incidents: 1, alerts: 3 },
];

const deploymentData = [
  { time: '12:00', deploys: 0, duration: 5 },
  { time: '12:30', deploys: 1, duration: 8 },
  { time: '13:00', deploys: 1, duration: 8 },
  { time: '13:30', deploys: 1, duration: 8 },
  { time: '14:00', deploys: 1, duration: 8 },
];

export const IncidentChart: React.FC = () => (
  <div className="chart-container" style={{ height: '200px' }}>
    <h4 style={{ fontSize: '0.875rem', color: 'var(--text-secondary)', marginBottom: '8px' }}>Incident & Alert Volume</h4>
    <ResponsiveContainer width="100%" height="100%">
      <AreaChart data={incidentData} margin={{ top: 0, right: 0, left: -20, bottom: 0 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="var(--border-subtle)" />
        <XAxis dataKey="time" tick={{ fill: 'var(--text-secondary)', fontSize: '0.75rem' }} />
        <YAxis tick={{ fill: 'var(--text-secondary)', fontSize: '0.75rem' }} />
        <Tooltip
          contentStyle={{ background: 'var(--glass-bg)', border: '1px solid var(--border-subtle)', borderRadius: '8px', padding: '8px' }}
          labelStyle={{ color: 'var(--text-secondary)' }}
          itemStyle={{ color: 'var(--text-primary)' }}
        />
        <Area type="monotone" dataKey="incidents" stackId="a" stroke="var(--accent-primary)" fill="rgba(245, 158, 11, 0.2)" />
        <Area type="monotone" dataKey="alerts" stackId="a" stroke="var(--cat-ai)" fill="rgba(123, 31, 162, 0.2)" />
      </AreaChart>
    </ResponsiveContainer>
  </div>
);

export const DeploymentChart: React.FC = () => (
  <div className="chart-container" style={{ height: '200px' }}>
    <h4 style={{ fontSize: '0.875rem', color: 'var(--text-secondary)', marginBottom: '8px' }}>Deployment Activity</h4>
    <ResponsiveContainer width="100%" height="100%">
      <LineChart data={deploymentData} margin={{ top: 0, right: 0, left: -20, bottom: 0 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="var(--border-subtle)" />
        <XAxis dataKey="time" tick={{ fill: 'var(--text-secondary)', fontSize: '0.75rem' }} />
        <YAxis tick={{ fill: 'var(--text-secondary)', fontSize: '0.75rem' }} />
        <Tooltip
          contentStyle={{ background: 'var(--glass-bg)', border: '1px solid var(--border-subtle)', borderRadius: '8px', padding: '8px' }}
          labelStyle={{ color: 'var(--text-secondary)' }}
          itemStyle={{ color: 'var(--text-primary)' }}
        />
        <Line type="monotone" dataKey="deploys" stroke="var(--cat-data)" strokeWidth={2} dot={{ fill: 'var(--cat-data)', r: 4 }} />
        <Line type="monotone" dataKey="duration" stroke="var(--text-secondary)" strokeWidth={1} dot={{ fill: 'var(--text-secondary)', r: 4 }} />
      </LineChart>
    </ResponsiveContainer>
  </div>
);

export const TelemetryChart: React.FC = () => (
  <div className="chart-container" style={{ height: '200px' }}>
    <h4 style={{ fontSize: '0.875rem', color: 'var(--text-secondary)', marginBottom: '8px' }}>Telemetry Volume</h4>
    <ResponsiveContainer width="100%" height="100%">
      <LineChart data={incidentData} margin={{ top: 0, right: 0, left: -20, bottom: 0 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="var(--border-subtle)" />
        <XAxis dataKey="time" tick={{ fill: 'var(--text-secondary)', fontSize: '0.75rem' }} />
        <YAxis tick={{ fill: 'var(--text-secondary)', fontSize: '0.75rem' }} />
        <Tooltip
          contentStyle={{ background: 'var(--glass-bg)', border: '1px solid var(--border-subtle)', borderRadius: '8px', padding: '8px' }}
          labelStyle={{ color: 'var(--text-secondary)' }}
          itemStyle={{ color: 'var(--text-primary)' }}
        />
        <Line type="monotone" dataKey="alerts" stroke="var(--cat-observability)" strokeWidth={2} dot={{ fill: 'var(--cat-observability)', r: 4 }} />
      </LineChart>
    </ResponsiveContainer>
  </div>
);
