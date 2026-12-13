import React from 'react';
import { Server, HardDrive, Layers, AlertTriangle, CheckCircle } from 'lucide-react';
import { SEED_MCP_SERVERS } from '../api/seedData';

const MCPServerCard: React.FC<{ server: typeof SEED_MCP_SERVERS[0] }> = ({ server }) => (
  <div className="glass" style={{ padding: '16px', borderRadius: '12px', marginBottom: '12px' }}>
    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '8px' }}>
      <h4 style={{ fontSize: '0.875rem', fontWeight: 600 }}>{server.name}</h4>
      <div style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
        <Server size={14} style={{ color: 'var(--cat-ai)' }} />
        <span style={{ fontSize: '0.75rem', color: server.status === 'connected' ? 'var(--success)' : 'var(--cat-safety)' }}>
          {server.status}
        </span>
      </div>
    </div>
    <p style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', marginBottom: '8px' }}>
      {server.description}
    </p>
    <div style={{ display: 'flex', gap: '6px' }}>
      {server.tools?.map((tool) => (
        <span
          key={tool}
          style={{
            fontSize: '0.7rem',
            padding: '4px 8px',
            borderRadius: '8px',
            background: 'rgba(66, 153, 225, 0.1)',
            color: 'var(--cat-infra)',
          }}
        >
          {tool}
        </span>
      ))}
    </div>
  </div>
);

export const MCP: React.FC = () => {
  return (
    <div style={{ padding: '24px' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
        <h2 style={{ fontSize: '1.5rem', fontWeight: 700 }}>MCP & Tool Registry</h2>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <div style={{ width: '8px', height: '8px', borderRadius: '50%', background: 'var(--success)', display: 'inline-block' }} />
          <span style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', fontWeight: 600 }}>All servers connected</span>
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '16px', marginBottom: '24px' }}>
        <div className="glass" style={{ padding: '16px' }}>
          <h3 style={{ fontSize: '0.875rem', color: 'var(--cat-ai)', marginBottom: '8px', fontWeight: 700 }}>
            Kubernetes Tools
          </h3>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>
            <div style={{ marginBottom: '4px' }}>
              <strong>Pod Status:</strong> Query pod health and resource limits
            </div>
            <div style={{ marginBottom: '4px' }}>
              <strong>Deployment Rollout:</strong> Check deployment rollout status
            </div>
            <div style={{ marginBottom: '4px' }}>
              <strong>Events:</strong> Filter events by kind/reason
            </div>
            <div style={{ marginBottom: '4px' }}>
              <strong>Logs:</strong> Stream container logs with tail/since
            </div>
            <div style={{ marginBottom: '4px' }}>
              <strong>Node Health:</strong> Monitor node health metrics
            </div>
          </div>
        </div>
        <div className="glass" style={{ padding: '16px' }}>
          <h3 style={{ fontSize: '0.875rem', color: 'var(--cat-ai)', marginBottom: '88px', fontWeight: 700 }}>
            Audit & RBAC
          </h3>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>
            <div style={{ marginBottom: '4px' }}>
              <strong>Namespace Allowlist:</strong> opspilot, monitoring
            </div>
            <div style={{ marginBottom: '4px' }}>
              <strong>Permission:</strong> Read-only access only
            </div>
            <div style={{ marginBottom: '4px' }}>
              <strong>Timeout:</strong> 30s per request
            </div>
            <div style={{ marginBottom: '4px' }}>
              <strong>Rate Limit:</strong> 100 req/min
            </div>
          </div>
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '16px' }}>
        <div className="glass" style={{ padding: '16px' }}>
          <h4 style={{ fontSize: '0.875rem', fontWeight: 600, marginBottom: '8px' }}>Registered Servers</h4>
          {SEED_MCP_SERVERS.map((server) => (
            <MCPServerCard key={server.name} server={server} />
          ))}
        </div>
        <div className="glass" style={{ padding: '16px' }}>
          <h4 style={{ fontSize: '0.875rem', fontWeight: 600, marginBottom: '8px' }}>Tool Contracts</h4>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>
            <div style={{ marginBottom: '4px' }}>
              <strong>Input Schema:</strong> JSON Schema validation
            </div>
            <div style={{ marginBottom: '4px' }}>
              <strong>Output Schema:</strong> Structured response format
            </div>
            <div style={{ marginBottom: '4px' }}>
              <strong>Timeout:</strong> 30 seconds
            </div>
            <div style={{ marginBottom: '4px' }}>
              <strong>Reconnect:</strong> Automatic on failure
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};