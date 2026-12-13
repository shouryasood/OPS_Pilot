import React, { useState, useRef } from 'react';
import { Bell, Search, User, Moon, Sun, X, ChevronRight } from 'lucide-react';
import { useTheme } from '../context/ThemeContext';

export const TopBar: React.FC = () => {
  const { theme, toggleTheme } = useTheme();
  const [notificationsOpen, setNotificationsOpen] = useState(false);
  const bellRef = useRef<HTMLButtonElement>(null);

  const notifications = [
    { id: 1, title: 'Payment service high 5xx rate', time: '2m ago', severity: 'SEV1', read: false },
    { id: 2, title: 'Deployment payment-service v2.1.0', time: '15m ago', severity: 'SEV3', read: true },
    { id: 3, title: 'MCP Kubernetes server reconnected', time: '1h ago', severity: 'SEV4', read: true },
  ];

  return (
    <header className="glass" style={{ padding: '16px 24px', display: 'flex', alignItems: 'center', justifyContent: 'space-between', position: 'relative', zIndex: 100 }}>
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
          ref={bellRef}
          onClick={(e) => {
            e.stopPropagation();
            setNotificationsOpen(!notificationsOpen);
          }}
          style={{ background: 'transparent', border: 'none', cursor: 'pointer', position: 'relative' }}
        >
          <Bell size={20} style={{ color: 'var(--text-secondary)' }} />
          {notifications.some(n => !n.read) && (
            <div style={{ position: 'absolute', top: '-2px', right: '-2px', width: '8px', height: '8px', background: 'var(--danger)', borderRadius: '50%', border: '2px solid var(--bg-color)' }} />
          )}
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

        {notificationsOpen && (
          <div style={{
            position: 'absolute',
            top: '45px',
            right: 0,
            width: '340px',
            background: 'var(--bg-color)',
            border: '1px solid var(--card-border)',
            borderRadius: '12px',
            boxShadow: '0 10px 40px rgba(0,0,0,0.4)',
            zIndex: 200,
            animation: 'slideDown 0.2s ease-out',
          }}>
            <div style={{ padding: '16px 20px', borderBottom: '1px solid var(--card-border)', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <h3 style={{ fontSize: '0.875rem', fontWeight: 600, color: 'var(--text-primary)' }}>Notifications ({notifications.filter(n => !n.read).length} new)</h3>
              <button onClick={() => setNotificationsOpen(false)} style={{ background: 'none', border: 'none', cursor: 'pointer', padding: '4px' }}>
                <X size={18} />
              </button>
            </div>
            <div style={{ maxHeight: '400px', overflowY: 'auto', padding: '8px' }}>
              {notifications.length === 0 ? (
                <div style={{ padding: '20px', textAlign: 'center', color: 'var(--text-secondary)' }}>No notifications</div>
              ) : (
                notifications.map((n) => (
                  <div key={n.id} style={{
                    display: 'flex',
                    gap: '10px',
                    padding: '12px',
                    borderRadius: '8px',
                    background: n.read ? 'transparent' : 'rgba(59, 130, 246, 0.08)',
                    cursor: 'pointer',
                    border: '1px solid transparent',
                    marginBottom: '6px',
                    transition: 'background 0.2s',
                  }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '6px', flexShrink: 0 }}>
                      <div style={{ width: '8px', height: '8px', borderRadius: '50%', background: n.severity === 'SEV1' ? 'var(--danger)' : n.severity === 'SEV2' ? 'var(--accent-secondary)' : n.severity === 'SEV3' ? 'var(--cat-observability)' : 'var(--success)' }} />
                      <ChevronRight size={12} style={{ color: 'var(--text-muted)', opacity: 0.5 }} />
                    </div>
                    <div style={{ flex: 1 }}>
                      <div style={{ fontSize: '0.85rem', fontWeight: 500, color: 'var(--text-primary)', marginBottom: '2px' }}>{n.title}</div>
                      <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', display: 'flex', alignItems: 'center', gap: '6px' }}>
                        <span>{n.time}</span>
                        <span style={{ padding: '1px 6px', borderRadius: '4px', background: 'var(--glass-bg)', fontSize: '0.65rem', textTransform: 'uppercase' }}>{n.severity}</span>
                      </div>
                    </div>
                  </div>
                ))
              )}
            </div>
          </div>
        )}
    </header>
  );
};
