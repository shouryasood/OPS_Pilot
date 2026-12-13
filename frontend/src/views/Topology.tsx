import React, { useState } from 'react';
import { Server, X, ChevronRight } from 'lucide-react';

const clusterData = [
  { name: 'kind-opspilot', nodes: 2, status: 'Ready', pods: 14, deployments: 5, services: 8 },
  { name: 'staging', nodes: 3, status: 'Ready', pods: 28, deployments: 12, services: 15 },
  { name: 'prod', nodes: 5, status: 'Degraded', pods: 45, deployments: 20, services: 22 },
];

export const Topology: React.FC = () => {
  const [selectedCluster, setSelectedCluster] = useState<string | null>(null);

  if (selectedCluster) {
    const cluster = clusterData.find(c => c.name === selectedCluster);
    if (!cluster) {
      return <div style={{ padding: '24px' }}>Cluster not found.</div>;
    }
    return (
      <div style={{ padding: '24px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '24px' }}>
          <button onClick={() => setSelectedCluster(null)} style={{ background: 'transparent', border: 'none', cursor: 'pointer' }}>
            <X size={20} />
          </button>
          <Server size={24} style={{ color: 'var(--cat-infra)' }} />
          <h2 style={{ fontSize: '1.5rem', fontWeight: 700, marginBottom: 0 }}>{cluster.name}</h2>
          <span style={{ fontSize: '0.75rem', padding: '2px 8px', borderRadius: '10px', background: cluster.status === 'Ready' ? 'rgba(16, 185, 129, 0.1)' : 'rgba(245, 158, 11, 0.1)', color: cluster.status === 'Ready' ? 'var(--success)' : 'var(--accent-primary)', fontWeight: 600 }}>
            {cluster.status}
          </span>
        </div>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '16px' }}>
          <div className="glass" style={{ padding: '20px', borderRadius: '12px' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '8px' }}>
              <h4 style={{ fontSize: '0.875rem', fontWeight: 600, color: 'var(--text-secondary)' }}>Nodes</h4>
              <span style={{ fontSize: '1.25rem', fontWeight: 700, color: 'var(--text-primary)' }}>{cluster.nodes}</span>
            </div>
          </div>
          <div className="glass" style={{ padding: '20px', borderRadius: '12px' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '8px' }}>
              <h4 style={{ fontSize: '0.875rem', fontWeight: 600, color: 'var(--text-secondary)' }}>Pods</h4>
              <span style={{ fontSize: '1.25rem', fontWeight: 700, color: 'var(--text-primary)' }}>{cluster.pods}</span>
            </div>
          </div>
          <div className="glass" style={{ padding: '20px', borderRadius: '12px' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '8px' }}>
              <h4 style={{ fontSize: '0.875rem', fontWeight: 600, color: 'var(--text-secondary)' }}>Deployments</h4>
              <span style={{ fontSize: '1.25rem', fontWeight: 700, color: 'var(--text-primary)' }}>{cluster.deployments}</span>
            </div>
          </div>
          <div className="glass" style={{ padding: '20px', borderRadius: '12px' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '8px' }}>
              <h4 style={{ fontSize: '0.875rem', fontWeight: 600, color: 'var(--text-secondary)' }}>Services</h4>
              <span style={{ fontSize: '1.25rem', fontWeight: 700, color: 'var(--text-primary)' }}>{cluster.services}</span>
            </div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div style={{ padding: '24px' }}>
      <h2 style={{ fontSize: '1.5rem', fontWeight: 700, marginBottom: '20px' }}>Topology & Readiness</h2>
      <div className="glass" style={{ padding: '24px', borderRadius: '12px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '16px' }}>
          <Server size={24} style={{ color: 'var(--cat-infra)' }} />
          <h3 style={{ fontSize: '1.1rem', fontWeight: 600 }}>Kind Kubernetes Cluster</h3>
        </div>
        <p style={{ color: 'var(--text-secondary)', marginBottom: '16px' }}>
          Visualizing the local development cluster environment.
        </p>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(250px, 1fr))', gap: '16px' }}>
          {clusterData.map((c) => (
            <div key={c.name} className="glass" style={{ padding: '16px', borderRadius: '8px', cursor: 'pointer', transition: 'all 0.2s', border: '1px solid transparent' }} onClick={() => setSelectedCluster(c.name)}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '12px' }}>
                <h4 style={{ fontSize: '0.875rem', fontWeight: 600 }}>{c.name}</h4>
                <span style={{ fontSize: '0.7rem', padding: '2px 8px', borderRadius: '10px', background: c.status === 'Ready' ? 'rgba(16, 185, 129, 0.1)' : 'rgba(245, 158, 11, 0.1)', color: c.status === 'Ready' ? 'var(--success)' : 'var(--accent-primary)', fontWeight: 600 }}>
                  {c.status}
                </span>
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px', marginBottom: '12px' }}>
                <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>Nodes</div>
                <div style={{ fontSize: '0.875rem', fontWeight: 600, color: 'var(--text-primary)' }}>{c.nodes}</div>
                <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>Pods</div>
                <div style={{ fontSize: '0.875rem', fontWeight: 600, color: 'var(--text-primary)' }}>{c.pods}</div>
              </div>
              <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', textAlign: 'right' }}>
                Click to view details →
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
