import React, { useState } from 'react';
import { SEED_MCP_SERVERS } from '../api/seedData';
import { McpServerItem } from '../api/types';

export const MCP: React.FC = () => {
  return (
    <div style={{ padding: '24px' }}>
      <h2 style={{ fontSize: '1.5rem', fontWeight: 700, marginBottom: '20px' }}>MCP & Tool Registry</h2>
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: '16px' }}>
        {SEED_MCP_SERVERS.map((server: McpServerItem) => (
          <div key={server.name} className="glass" style={{ padding: '16px', borderRadius: '12px' }}>
            <h3 style={{ fontSize: '1rem', fontWeight: 600, marginBottom: '8px' }}>{server.name}</h3>
            <p style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', marginBottom: '16px' }}>
              Status: {server.status}
            </p>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px' }}>
              {server.tools?.map((tool) => (
                <span
                  key={tool.name}
                  style={{
                    fontSize: '0.7rem',
                    padding: '4px 8px',
                    borderRadius: '8px',
                    background: 'rgba(75, 85, 99, 0.1)',
                  }}
                >
                  {tool.name}
                </span>
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
