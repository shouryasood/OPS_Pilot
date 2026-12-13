import React, { useState } from 'react';
import { Filter, BookOpen, Search } from 'lucide-react';
import { SEED_INCIDENTS } from '../api/seedData';
import { SEED_RUNBOOKS } from '../api/seedData';

const RunbookCard: React.FC<{ runbook: typeof SEED_RUNBOOKS[0] }> = ({ runbook }) => (
  <div className="glass" style={{ padding: '16px', borderRadius: '12px', marginBottom: '12px' }}>
    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '8px' }}>
      <h4 style={{ fontSize: '0.875rem', fontWeight: 600 }}>{runbook.title}</h4>
      <div style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
        <BookOpen size={14} style={{ color: 'var(--cat-ai)' }} />
        <span style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>{runbook.type}</span>
      </div>
    </div>
    <p style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', marginBottom: '8px' }}>
      {runbook.summary}
    </p>
    <div style={{ display: 'flex', gap: '6px' }}>
      {runbook.tags?.map((tag) => (
        <span
          key={tag}
          style={{
            fontSize: '0.7rem',
            padding: '4px 8px',
            borderRadius: '8px',
            background: 'rgba(123, 31, 162, 0.1)',
            color: 'var(--cat-ai)',
          }}
        >
          {tag}
        </span>
      ))}
    </div>
  </div>
);

export const Investigations: React.FC = () => {
  const [search, setSearch] = useState('');
  const activeIncident = SEED_INCIDENTS[0];

  const filteredRunbooks = SEED_RUNBOOKS.filter(runbook =>
    runbook.title.toLowerCase().includes(search.toLowerCase()) ||
    runbook.summary.toLowerCase().includes(search.toLowerCase())
  );

  return (
    <div style={{ padding: '24px' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
        <h2 style={{ fontSize: '1.5rem', fontWeight: 700 }}>Investigations & Runbooks</h2>
        <div style={{ display: 'flex', gap: '8px' }}>
          <div className="glass" style={{ padding: '8px 12px', borderRadius: '8px' }}>
            <Filter size={16} style={{ color: 'var(--text-secondary)' }} />
          </div>
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr', gap: '16px', marginBottom: '24px' }}>
        <div className="glass" style={{ padding: '16px', background: 'rgba(123, 31, 162, 0.05)' }}>
          <h3 style={{ fontSize: '0.875rem', color: 'var(--cat-ai)', marginBottom: '8px', fontWeight: 700 }}>
            Runbooks Aligned to Incident
          </h3>
          <p style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', marginBottom: '12px' }}>
            Matching runbooks for {activeIncident.title}
          </p>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
            <RunbookCard runbook={SEED_RUNBOOKS[0]} />
            <RunbookCard runbook={SEED_RUNBOOKS[1]} />
          </div>
        </div>
      </div>
    </div>
  );
};