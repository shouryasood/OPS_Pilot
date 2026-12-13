import React from 'react';
import { Clock, AlertCircle, TrendingUp, TrendingDown } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import { IncidentItem } from '../api/types';

interface IncidentCardProps {
  incident: IncidentItem;
}

export const IncidentCard: React.FC<IncidentCardProps> = ({ incident }) => {
  const navigate = useNavigate();
  const statusColor = {
    'DETECTED': 'var(--accent-secondary)',
    'ACKNOWLEDGED': 'var(--cat-people)',
    'INVESTIGATING': 'var(--cat-ai)',
    'ANALYSIS_COMPLETE': 'var(--cat-observe)',
    'AWAITING_APPROVAL': 'var(--accent-primary)',
    'APPROVED': 'var(--success)',
    'REMEDIATING': 'var(--accent-secondary)',
    'VERIFYING': 'var(--cat-data)',
    'RESOLVED': 'var(--cat-safety)',
    'CLOSED': 'var(--text-secondary)',
    'INVESTIGATION_FAILED': 'var(--danger)',
    'REMEDIATION_FAILED': 'var(--danger)',
    'REJECTED': 'var(--danger)',
  }[incident.status];

  const severityColor = {
    'SEV1': 'var(--danger)',
    'SEV2': 'var(--accent-secondary)',
    'SEV3': 'var(--cat-observe)',
    'SEV4': 'var(--text-secondary)',
  }[incident.severity];

  const getConfidenceIcon = (confidence: number) => {
    if (confidence >= 0.8) return <TrendingUp size={16} color="var(--success)" />;
    if (confidence >= 0.5) return <TrendingDown size={16} color="var(--accent-primary)" />;
    return <TrendingDown size={16} color="var(--danger)" />;
  };

  return (
    <div
      className="glass"
      onClick={() => navigate(`/incidents/${incident.id}`)}
      style={{
        padding: '20px',
        borderRadius: '16px',
        cursor: 'pointer',
        transition: 'transform 0.2s ease, box-shadow 0.2s ease',
        ':hover': { transform: 'translateY(-2px)', boxShadow: '0 4px 12px rgba(0,0,0,0.1)' },
      }}
    >
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
          <div style={{ width: '8px', height: '8px', borderRadius: '50%', background: statusColor, flexShrink: 0 }} />
          <h3 style={{ fontSize: '1.1rem', fontWeight: 600, margin: 0 }}>{incident.title}</h3>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <div
            className="badge"
            style={{ padding: '4px 8px', borderRadius: '12px', fontSize: '0.75rem', fontWeight: 600, background: 'rgba(59, 130, 246, 0.1)', color: 'var(--cat-people)', border: '1px solid rgba(59, 130, 246, 0.2)' }}
          >
            {incident.service}
          </div>
          <div
            className="badge"
            style={{ padding: '4px 8px', borderRadius: '12px', fontSize: '0.75rem', fontWeight: 600, background: 'rgba(16, 185, 129, 0.1)', color: 'var(--success)', border: '1px solid rgba(16, 185, 129, 0.2)' }}
          >
            {incident.alertOccurrences} alerts
          </div>
        </div>
      </div>

      <div style={{ display: 'flex', gap: '16px', marginBottom: '16px' }}>
        <div style={{ flex: 1 }}>
          <div style={{ fontSize: '0.875rem', color: 'var(--text-secondary)', marginBottom: '4px' }}>Environment</div>
          <div style={{ fontSize: '0.875rem', fontWeight: 500 }}>{incident.environment}</div>
        </div>
        <div style={{ flex: 1 }}>
          <div style={{ fontSize: '0.875rem', color: 'var(--text-secondary)', marginBottom: '4px' }}>Status</div>
          <div style={{ fontSize: '0.875rem', fontWeight: 500, color: statusColor }}>{incident.status}</div>
        </div>
        <div style={{ flex: 1 }}>
          <div style={{ fontSize: '0.875rem', color: 'var(--text-secondary)', marginBottom: '4px' }}>Severity</div>
          <div style={{ fontSize: '0.875rem', fontWeight: 500, color: severityColor }}>{incident.severity}</div>
        </div>
      </div>

      <div style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>
        {incident.description}
      </div>
    </div>
  );
};
