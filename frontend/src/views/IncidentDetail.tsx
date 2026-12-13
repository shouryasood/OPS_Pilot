import React from 'react';
import { useParams } from 'react-router-dom';
import { SEED_INCIDENTS } from '../api/seedData';

export const IncidentDetail: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const incident = SEED_INCIDENTS.find(inc => inc.id === id);

  if (!incident) {
    return <div style={{ padding: '24px' }}>Incident {id} not found.</div>;
  }

  return (
    <div style={{ padding: '24px' }}>
      <h2 style={{ fontSize: '1.5rem', fontWeight: 700 }}>{incident.title}</h2>
      <p style={{ color: 'var(--text-secondary)' }}>Status: {incident.status} | Severity: {incident.severity}</p>
      <div className="glass" style={{ padding: '24px', marginTop: '16px' }}>
        <h3 style={{ marginBottom: '12px' }}>Description</h3>
        <p>{incident.description}</p>
        
        <h3 style={{ marginTop: '20px', marginBottom: '12px' }}>War Room</h3>
        <p>This is where the unified timeline and evidence locker will appear for {id}.</p>
      </div>
    </div>
  );
};
