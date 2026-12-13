import React, { useState } from 'react';
import { Filter, BookOpen, X, ExternalLink } from 'lucide-react';
import { SEED_INCIDENTS, SEED_RUNBOOKS } from '../api/seedData';
import { RunbookItem } from '../api/types';

const RunbookCard: React.FC<{ runbook: RunbookItem; onClick: () => void }> = ({ runbook, onClick }) => (
  <div className="glass" style={{ padding: '16px', borderRadius: '12px', marginBottom: '12px', cursor: 'pointer' }} onClick={onClick}>
    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '8px' }}>
      <h4 style={{ fontSize: '0.875rem', fontWeight: 600 }}>{runbook.title}</h4>
      <div style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
        <BookOpen size={14} style={{ color: 'var(--cat-ai)' }} />
        <span style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>{runbook.source}</span>
      </div>
    </div>
    <div style={{ display: 'flex', gap: '6px' }}>
      {runbook.symptoms?.map((tag: string) => (
        <span key={tag} style={{ fontSize: '0.7rem', padding: '4px 8px', borderRadius: '8px', background: 'rgba(123, 31, 162, 0.1)', color: 'var(--cat-ai)' }}>
          {tag}
        </span>
      ))}
    </div>
  </div>
);

export const Investigations: React.FC = () => {
  const [selectedRunbook, setSelectedRunbook] = useState<RunbookItem | null>(null);
  const activeIncident = SEED_INCIDENTS[0];

  return (
    <div style={{ padding: '24px' }}>
      <h2 style={{ fontSize: '1.5rem', fontWeight: 700, marginBottom: '20px' }}>Investigations & Runbooks</h2>
      
      <div style={{ display: 'grid', gridTemplateColumns: '1fr', gap: '16px', marginBottom: '24px' }}>
        <div className="glass" style={{ padding: '16px', background: 'rgba(123, 31, 162, 0.05)' }}>
          <h3 style={{ fontSize: '0.875rem', color: 'var(--cat-ai)', marginBottom: '8px', fontWeight: 700 }}>Runbooks Aligned to Incident</h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
            {SEED_RUNBOOKS.map((rb) => (
              <RunbookCard key={rb.id} runbook={rb} onClick={() => setSelectedRunbook(rb)} />
            ))}
          </div>
        </div>
      </div>

      {selectedRunbook && (
        <div style={{ position: 'fixed', top: 0, left: 0, right: 0, bottom: 0, background: 'rgba(0,0,0,0.5)', display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 1000 }}>
          <div className="glass" style={{ padding: '24px', borderRadius: '16px', width: '600px', maxHeight: '80vh', overflowY: 'auto' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px' }}>
                <h3 style={{ fontSize: '1.25rem' }}>{selectedRunbook.title}</h3>
                <button onClick={() => setSelectedRunbook(null)}><X /></button>
            </div>
            <pre style={{ fontSize: '0.85rem', whiteSpace: 'pre-wrap', background: 'var(--bg-secondary)', padding: '16px', borderRadius: '8px' }}>
                {JSON.stringify(selectedRunbook, null, 2)}
            </pre>
            <button style={{ marginTop: '16px', padding: '12px 24px', background: 'var(--accent-primary)', color: 'white', borderRadius: '8px', border: 'none', cursor: 'pointer', display: 'flex', alignItems: 'center', gap: '8px' }}
                onClick={() => {
                  const rb = selectedRunbook!;
                  const service = rb.title.toLowerCase().includes('cpu') ? 'payment' : 'database';
                  const errorType = rb.title.includes('CrashLoop') ? 'Pod CrashLoopBackOff' : rb.title.includes('CPU') ? 'High CPU Usage' : rb.title.includes('Memory') ? 'Memory Pressure' : rb.title.includes('Database') ? 'Database Timeout' : rb.title.includes('Latency') ? 'High Latency' : 'Unknown Error';
                  const plan = `# Claude Remediation Plan\n\n## Incident: ${rb.title}\n## Service: ${service}\n## Error Type: ${errorType}\n\n### Step 1: Assessment\nCheck ${service} health endpoint and pod status.\n\n### Step 2: Evidence\nQuery Prometheus metrics and Loki logs.\n\n### Step 3: Analysis\nCorrelate with deployment timestamp (2h window).\n\n### Step 4: Remediation\nRestart pods / rollback / scale as needed.\n\n### Step 5: Verification\nConfirm health returns 200, monitor 5 min.\n\n---\n*OpsPilot Claude Orchestrator*\n`;
                  const blob = new Blob([plan], { type: 'text/markdown' });
                  window.open(URL.createObjectURL(blob), '_blank');
                }}>
                <ExternalLink size={16} /> CLAUDE: GIVE SUGGESTION
            </button>
          </div>
        </div>
      )}
    </div>
  );
};
