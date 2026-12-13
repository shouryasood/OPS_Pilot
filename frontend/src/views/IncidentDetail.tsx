import React from 'react';
import { useParams } from 'react-router-dom';
import { SEED_INCIDENTS } from '../api/seedData';

export const IncidentDetail: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const incident = SEED_INCIDENTS.find(inc => inc.id === id);

  if (!incident) {
    return (
      <div style={{ padding: '24px', background: 'var(--glass-bg-hover)', borderRadius: '8px' }}>
        <h3 style={{ color: 'var(--cat-safety)' }}>Incident Not Found</h3>
        <p style={{ color: 'var(--text-secondary)' }}>
          Incident with ID{" "}<code style={{ color: 'var(--accent-primary)' }}>{id}</code>{" "}could not be found.
        </p>
        <div style={{ marginTop: '16px' }}>
          <a href="/incidents" style={{ color: 'var(--cat-people)', textDecoration: 'underline' }}>
            ← Go back to Incidents List
          </a>
        </div>
      </div>
    );
  }

  return (
    <div style={{ padding: '24px' }}>
      <h2 style={{ fontSize: '1.5rem', fontWeight: 700, marginBottom: '12px' }}>
        {incident.title}
      </h2>
      <div style={{ display: 'flex', gap: '16px', marginBottom: '16px', color: 'var(--text-secondary)' }}>
        <span>Status: {incident.status}</span>
        <span style={{ borderLeft: '1px solid var(--border-subtle)', paddingLeft: '8px', marginLeft: '8px' }}>|</span>
        <span>Severity: {incident.severity}</span>
      </div>
      <p style={{ fontSize: '0.875rem', marginBottom: '20px', lineHeight: '1.5' }}>
        {incident.description}
      </p>
      
      <div className="glass" style={{ padding: '20px', marginTop: '20px' }}>
        <h3 style={{ marginBottom: '12px', fontSize: '1.1rem', fontWeight: 700 }}>War Room</h3>
        <p style={{ fontSize: '0.875rem', color: 'var(--text-secondary)', marginBottom: '16px' }}>
          Incident ID: {incident.id}<br/>
          Service: {incident.service} | Environment: {incident.environment}<br/>
          Age: {incident.age} | Created: {incident.createdAt} | Updated: {incident.updatedAt}
        </p>
        
        {/* Quick stats grid */}
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '16px', marginTop: '16px', paddingTop: '16px', borderTop: '1px solid var(--border-subtle)' }}>
          <div>
            <div style={{ fontSize: '2rem', fontWeight: 700, color: 'var(--accent-primary)' }}>3</div>
            <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>Alert Occurrences</div>
          </div>
          <div>
            <div style={{ fontSize: '2rem', fontWeight: 700, color: 'var(--cat-ai)' }}>2</div>
            <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>Hypotheses</div>
          </div>
          <div>
            <div style={{ fontSize: '2rem', fontWeight: 700, color: 'var(--cat-observability)' }}>2</div>
            <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>Evidence Items</div>
          </div>
        </div>
      </div>
    </div>
  );
};
