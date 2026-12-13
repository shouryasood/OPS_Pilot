import React, { useState } from 'react';
import { Filter, AlertTriangle, CheckCircle, Clock, TrendingDown, TrendingUp } from 'lucide-react';
import { SEED_INCIDENTS } from '../api/seedData';

const IncidentRow: React.FC<{ incident: typeof SEED_INCIDENTS[0] }> = ({ incident }) => (
  <tr style={{ borderBottom: '1px solid var(--border-subtle)' }}>
    <td style={{ padding: '12px', fontSize: '0.875rem' }}>{incident.id}</td>
    <td style={{ padding: '12px', fontSize: '0.875rem', fontWeight: 600 }}>{incident.title}</td>
    <td style={{ padding: '12px' }}>
      <div
        style={{
          display: 'inline-flex',
          alignItems: 'center',
          gap: '6px',
          padding: '4px 8px',
          borderRadius: '12px',
          fontSize: '0.75rem',
          fontWeight: 600,
        }}
      >
        {incident.severity === 'critical' && (
          <AlertTriangle size={14} style={{ color: 'var(--cat-safety)' }} />
        )}
        {incident.severity === 'high' && (
          <AlertTriangle size={14} style={{ color: 'var(--cat-safety)' }} />
        )}
        {incident.severity === 'medium' && (
          <AlertTriangle size={14} style={{ color: 'var(--cat-observability)' }} />
        )}
        {incident.severity === 'low' && (
          <AlertTriangle size={14} style={{ color: 'var(--text-secondary)' }} />
        )}
        <span>{incident.severity.toUpperCase()}</span>
      </div>
    </td>
    <td style={{ padding: '12px', fontSize: '0.75rem' }}>{incident.service}</td>
    <td style={{ padding: '12px', fontSize: '0.75rem' }}>{incident.status}</td>
    <td style={{ padding: '12px', fontSize: '0.875rem', fontWeight: 600, textAlign: 'right' }}>{incident.age}</td>
  </tr>
);

export const Incidents: React.FC = () => {
  const [filter, setFilter] = useState('');
  const [statusFilter, setStatusFilter] = useState('');
  const [severityFilter, setSeverityFilter] = useState('');

  const filteredIncidents = SEED_INCIDENTS.filter(incident => {
    return (
      (!filter || incident.title.toLowerCase().includes(filter.toLowerCase())) &&
      (!statusFilter || incident.status === statusFilter) &&
      (!severityFilter || incident.severity === severityFilter)
    );
  });

  return (
    <div style={{ padding: '24px' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
        <h2 style={{ fontSize: '1.5rem', fontWeight: 700 }}>Incidents & Lifecycle</h2>
        <div style={{ display: 'flex', gap: '8px' }}>
          <div className="glass" style={{ padding: '8px 12px', borderRadius: '8px' }}>
            <Filter size={16} style={{ color: 'var(--text-secondary)' }} />
          </div>
        </div>
      </div>

      {/* Filters */}
      <div style={{ display: 'flex', gap: '12px', marginBottom: '20px' }}>
        <input
          type="text"
          placeholder="Filter incidents..."
          value={filter}
          onChange={(e) => setFilter(e.target.value)}
          style={{ padding: '8px 12px', borderRadius: '8px', border: '1px solid var(--border-subtle)', flex: '1' }}
        />
        <select
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
          style={{ padding: '8px 12px', borderRadius: '8px', border: '1px solid var(--border-subtle)' }}
        >
          <option value="">All Status</option>
          <option value="DETECTED">Detected</option>
          <option value="ACKNOWLEDGED">Acknowledged</option>
          <option value="INVESTIGATING">Investigating</option>
          <option value="AWAITING_APPROVAL">Awaiting Approval</option>
          <option value="APPROVED">Approved</option>
          <option value="REMEDIATING">Remediating</option>
          <option value="VERIFYING">Verifying</option>
          <option value="RESOLVED">Resolved</option>
        </select>
        <select
          value={severityFilter}
          onChange={(e) => setSeverityFilter(e.target.value)}
          style={{ padding: '8px 12px', borderRadius: '8px', border: '1px solid var(--border-subtle)' }}
        >
          <option value="">All Severity</option>
          <option value="critical">Critical (SEV1)</option>
          <option value="high">High (SEV2)</option>
          <option value="medium">Medium (SEV3)</option>
          <option value="low">Low (SEV4)</option>
        </select>
      </div>

      {/* Incident Table */}
      <div className="glass" style={{ borderRadius: '12px', overflow: 'hidden' }}>
        <table style={{ width: '100%', borderCollapse: 'collapse' }}>
          <thead>
            <tr style={{ background: 'var(--glass-bg-hover)', borderBottom: '1px solid var(--border-subtle)' }}>
              <th style={{ padding: '12px', textAlign: 'left', fontSize: '0.75rem', color: 'var(--text-secondary)', fontWeight: 600 }}>ID</th>
              <th style={{ padding: '12px', textAlign: 'left', fontSize: '0.75rem', color: 'var(--text-secondary)', fontWeight: 600 }}>Title</th>
              <th style={{ padding: '12px', textAlign: 'left', fontSize: '0.75rem', color: 'var(--text-secondary)', fontWeight: 600 }}>Severity</th>
              <th style={{ padding: '12px', textAlign: 'left', fontSize: '0.75rem', color: 'var(--text-secondary)', fontWeight: 600 }}>Service</th>
              <th style={{ padding: '12px', textAlign: 'left', fontSize: '0.75rem', color: 'var(--text-secondary)', fontWeight: 600 }}>Status</th>
              <th style={{ padding: '12px', textAlign: 'right', fontSize: '0.75rem', color: 'var(--text-secondary)', fontWeight: 600 }}>Age</th>
            </tr>
          </thead>
          <tbody>
            {filteredIncidents.map((incident) => (
              <IncidentRow key={incident.id} incident={incident} />
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};
