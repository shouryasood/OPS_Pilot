import React from 'react';
import { Bell, Search, User, Moon, Sun } from 'lucide-react';
import { useTheme } from '../context/ThemeContext';

export const TopBar: React.FC = () => {
  const { theme, toggleTheme } = useTheme();

  return (
    <header className="glass" style={{ padding: '16px 24px', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
      {/* Search */}
      <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
        <Search size={20} style={{ color: 'var(--text-secondary)' }} />
        <input
          type="text"
        
          placeholder="Search incidents, runbooks, deployments..."
          style={{
            padding: '8px 12px',
            borderRadius: '8px',
            border: '1px solid var(--border-subtle)',
            background: 'var(--glass-bg)',
            color: 'var(--text-primary)',
            fontSize: '0.875rem',
            width: '240px',
            outline: 'none',
          }}
        />
      </div>

      {/* Status Pills */}
      <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <div style={{ width: '8px', height: '8px', borderRadius: '50%', background: 'var(--success)', display: 'inline-block' }} />
          <span style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', fontWeight: 600 }}>16 Tests Passed</span>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <div style={{ width: '8px', height: '8px', borderRadius: '50%', background: 'var(--accent-primary)', display: 'inline-block' }} />
          <span style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', fontWeight: 600 }}>1 Active Incident</span>
        </div>
      </div>

      {/* Actions */}
      <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
        <button
          onClick={() => {
            // TODO: Implement notifications
            console.log('Notifications clicked');
          }}
          style={{ background: 'transparent', border: 'none', cursor: 'pointer' }}
        >
          <Bell size={20} style={{ color: 'var(--text-secondary)' }} />
        </button>
        <button
          onClick={toggleTheme}
          style={{ background: 'transparent', border: 'none', cursor: 'pointer' }}
        >
          {theme === 'dark' ? (
            <Sun size={20} style={{ color: 'var(--accent-primary)' }} />
          ) : (
            <Moon size={20} style={{ color: 'var(--accent-primary)' }} />
          )}
        </button>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px', padding: '8px 12px', borderRadius: '20px', background: 'var(--glass-bg-hover)' }}>
          <User size={16} style={{ color: 'var(--cat-people)' }} />
          <span style={{ fontSize: '0.75rem', color: 'var(--text-primary)', fontWeight: 600 }}>SRE Operator</span>
        </div>
      </div>
    </header>
  );
};
