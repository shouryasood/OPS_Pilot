import React from 'react';
import { Bell, Search, Settings } from 'lucide-react';
import { useTheme } from '../context/ThemeContext';
import { useAuth } from '../context/AuthContext';

export const TopBar: React.FC = () => {
  const { theme } = useTheme();
  const { operator } = useAuth();

  return (
    <div
      className="glass"
      style={{
        padding: '12px 24px',
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
        borderBottom: '1px solid var(--card-border)',
      }}
    >
      <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
        <div style={{ position: 'relative' }}>
          <Search size={18} style={{ strokeWidth: 2.5 }} />
          <input
            type="text"
            placeholder="Search incidents, runbooks, tools..."
            style={{
              padding: '8px 12px',
              borderRadius: '8px',
              border: '1px solid var(--card-border)',
              background: 'var(--card-bg)',
              width: '240px',
              fontSize: '0.875rem',
            }}
          />
        </div>
        <div
          className="badge"
          style={{
            padding: '6px 12px',
            borderRadius: '20px',
            fontSize: '0.75rem',
            fontWeight: 600,
            background: 'rgba(245, 158, 11, 0.15)',
            color: 'var(--accent-primary)',
            border: '1px solid rgba(245, 158, 11, 0.3)',
          }}
        >
          Status: Normal
        </div>
        <div
          className="badge"
          style={{
            padding: '6px 12px',
            borderRadius: '20px',
            fontSize: '0.75rem',
            fontWeight: 600,
            background: 'rgba(16, 185, 129, 0.1)',
            color: 'var(--success)',
            border: '1px solid rgba(16, 185, 129, 0.2)',
          }}
        >
          Backend: 16/16 Tests Passed
        </div>
      </div>
      <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
        <button
          onClick={() => {
            // Notifications would open
          }}
          className="glass"
          style={{ padding: '8px', borderRadius: '8px' }}
        >
          <Bell size={18} />
        </button>
        <div
          className="badge"
          style={{
            padding: '8px 16px',
            borderRadius: '20px',
            fontSize: '0.75rem',
            fontWeight: 600,
            background: 'rgba(59, 130, 246, 0.1)',
            color: 'var(--cat-people)',
            border: '1px solid rgba(59, 130, 246, 0.2)',
          }}
        >
          {operator.name} ({operator.role})
        </div>
      </div>
    </div>
  );
};
