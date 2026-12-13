import React from 'react';
import { useTheme } from '../context/ThemeContext';
import { ToggleLeft, ToggleRight, Moon, Sun } from 'lucide-react';

export const Settings: React.FC = () => {
  const { theme, toggleTheme } = useTheme();

const isDark = theme === 'dark';

  return (
    <div style={{ padding: '24px', display: 'flex', flexDirection: 'column', gap: '16px' }}>
      <h2 style={{ fontSize: '1.5rem', fontWeight: 700, marginBottom: '16px' }}>Dashboard Settings</h2>

      <div className="glass" style={{ padding: '16px' }}>
        <h3 style={{ fontSize: '1rem', fontWeight: 600, marginBottom: '8px' }}>Theme</h3>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <Sun size={16} style={{ color: 'var(--text-secondary)' }} />
          <span style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>Light Mode</span>
          <button
            onClick={toggleTheme}
            className="glass"
              style={{ padding: '4px', borderRadius: '20px', background: 'var(--bg-secondary)', display: 'flex', alignItems: 'center', cursor: 'pointer' }}
          >
            <div
              style={{
                width: '24px',
                height: '24px',
                borderRadius: '50%',
                background: isDark ? 'var(--accent-primary)' : 'var(--success)',
                transform: isDark ? 'translateX(20px)' : 'translateX(0)',
                transition: 'transform 0.3s ease',
              }}
            />
          </button>
          <Moon size={16} style={{ color: 'var(--text-secondary)' }} />
          <span style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>Dark Mode</span>
        </div>
        <p style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', marginTop: '4px' }}>
          {isDark ? 'Currently in Dark Mode' : 'Currently in Light Mode'}
        </p>
      </div>

      <div className="glass" style={{ padding: '16px' }}>
        <h3 style={{ fontSize: '1rem', fontWeight: 600, marginBottom: '8px' }}>Tile Configuration</h3>
        <p style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>
          Configure which dashboard tiles are visible
        </p>
        <div style={{ marginTop: '12px', display: 'flex', flexDirection: 'column', gap: '8px' }}>
          <label style={{ fontSize: '0.875rem', fontWeight: 500 }}>
            <input type="checkbox" defaultChecked style={{ marginRight: '8px' }} /> Active Incidents
          </label>
          <label style={{ fontSize: '0.875rem', fontWeight: 500 }}>
            <input type="checkbox" defaultChecked style={{ marginRight: '8px' }} /> Test Status
          </label>
          <label style={{ fontSize: '0.875rem', fontWeight: 500 }}>
            <input type="checkbox" defaultChecked style={{ marginRight: '8px' }} /> Runbooks
          </label>
          <label style={{ fontSize: '0.875rem', fontWeight: 500 }}>
            <input type="checkbox" defaultChecked style={{ marginRight: '8px' }} /> Remediation Gate
          </label>
        </div>
      </div>
    </div>
  );
};
