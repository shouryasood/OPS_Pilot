import React from 'react';
import { useTheme } from '../context/ThemeContext';
import { Moon, Sun } from 'lucide-react';
export const Settings: React.FC = () => {
  const { theme, toggleTheme } = useTheme();
  const isDark = theme === 'dark';
  return (
    <div style={{ padding: '24px', display: 'flex', flexDirection: 'column', gap: '16px' }}>
      <h2 style={{ fontSize: '1.5rem', fontWeight: 700, marginBottom: '16px' }}>Dashboard Settings</h2>
      <div className='glass' style={{ padding: '16px' }}>
        <h3 style={{ fontSize: '1rem', fontWeight: 600, marginBottom: '8px' }}>Theme</h3>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <Sun size={16} style={{ color: 'var(--text-secondary)' }} />
          <span style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>Light Mode</span>
          <button onClick={toggleTheme} className='glass' style={{ padding: '4px', borderRadius: '20px', background: 'var(--bg-secondary)', display: 'flex', alignItems: 'center', cursor: 'pointer' }}>
            <div style={{ width: '24px', height: '24px', borderRadius: '50%', background: isDark ? 'var(--accent-primary)' : 'var(--success)', transform: isDark ? 'translateX(20px)' : 'translateX(0)', transition: 'transform 0.3s ease' }} />
          </button>
          <Moon size={16} style={{ color: 'var(--text-secondary)' }} />
          <span style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>Dark Mode</span>
        </div>
      </div>
      <div className='glass' style={{ padding: '16px' }}>
        <h3 style={{ fontSize: '1rem', fontWeight: 600, marginBottom: '8px' }}>Tile Configuration</h3>
        <p style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>Configure which dashboard tiles are visible</p>
        <div style={{ marginTop: '12px', display: 'flex', flexDirection: 'column', gap: '8px' }}>
          <label style={{ fontSize: '0.875rem', fontWeight: 500 }}><input type='checkbox' defaultChecked style={{ marginRight: '8px' }} /> Active Incidents</label>
          <label style={{ fontSize: '0.875rem', fontWeight: 500 }}><input type='checkbox' defaultChecked style={{ marginRight: '8px' }} /> Test Status</label>
          <label style={{ fontSize: '0.875rem', fontWeight: 500 }}><input type='checkbox' defaultChecked style={{ marginRight: '8px' }} /> Runbooks</label>
          <label style={{ fontSize: '0.875rem', fontWeight: 500 }}><input type='checkbox' defaultChecked style={{ marginRight: '8px' }} /> Remediation Gate</label>
        </div>
      </div>
      <div className='glass' style={{ padding: '16px' }}>
        <h3 style={{ fontSize: '1rem', fontWeight: 600, marginBottom: '8px' }}>Incident Notifications</h3>
        <p style={{ fontSize: '0.875rem', color: 'var(--text-secondary)', marginBottom: '12px' }}>Enter your email address to receive immediate alerts and links when an incident occurs.</p>
        <div style={{ display: 'flex', gap: '8px' }}>
          <input type='email' placeholder='sre-operator@company.com' style={{ flex: 1, padding: '8px 12px', borderRadius: '8px', border: '1px solid var(--border-subtle)', background: 'var(--glass-bg)', color: 'var(--text-primary)', outline: 'none' }} />
          <button onClick={() => alert('Email preference saved successfully!')} style={{ padding: '8px 16px', borderRadius: '8px', background: 'var(--accent-primary)', color: '#fff', border: 'none', cursor: 'pointer', fontWeight: 600 }}>Save</button>
        </div>
      </div>
    </div>
  );
};

