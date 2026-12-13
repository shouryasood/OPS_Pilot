import React from 'react';
import { NavLink } from 'react-router-dom';
import {
  LayoutDashboard,
  AlertTriangle,
  BookOpen,
  Cpu,
  ShieldCheck,
  Server,
} from 'lucide-react';

export const Sidebar: React.FC = () => {
  const navItems = [
    { to: '/', label: 'Overview Dashboard', icon: LayoutDashboard },
    { to: '/incidents', label: 'Incidents & Lifecycle', icon: AlertTriangle },
    { to: '/runbooks', label: 'Runbooks & Deploys', icon: BookOpen },
    { to: '/mcp', label: 'MCP & Tool Registry', icon: Cpu },
    { to: '/remediation', label: 'Remediation & Approvals', icon: ShieldCheck },
    { to: '/topology', label: 'Topology & Readiness', icon: Server },
  ];

  return (
    <aside className="sidebar glass" aria-label="Main Navigation">
      <div style={{ marginBottom: 32 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 12, marginBottom: 8 }}>
          <div
            style={{
              width: 36,
              height: 36,
              borderRadius: 10,
              background: 'linear-gradient(135deg, #F59E0B, #EA580C)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              fontWeight: 700,
              color: '#fff',
              fontSize: '1.2rem',
            }}
          >
            OP
          </div>
          <div>
            <h1 style={{ fontSize: '1.1rem', fontWeight: 700, letterSpacing: '-0.02em' }}>
              OpsPilot
            </h1>
            <p style={{ fontSize: '0.7rem', color: 'var(--text-secondary)' }}>
              AI SRE Platform
            </p>
          </div>
        </div>
      </div>

      <nav style={{ display: 'flex', flexDirection: 'column', gap: 6 }}>
        {navItems.map(item => {
          const Icon = item.icon;
          return (
            <NavLink
              key={item.to}
              to={item.to}
              style={({ isActive }) => ({
                display: 'flex',
                alignItems: 'center',
                gap: 12,
                padding: '10px 14px',
                borderRadius: 10,
                fontSize: '0.875rem',
                fontWeight: isActive ? 600 : 500,
                color: isActive ? 'var(--text-primary)' : 'var(--text-secondary)',
                background: isActive ? 'rgba(245, 158, 11, 0.15)' : 'transparent',
                border: isActive ? '1px solid rgba(245, 158, 11, 0.3)' : '1px solid transparent',
                textDecoration: 'none',
                transition: 'all 0.2s ease',
              })}
            >
              <Icon size={18} />
              <span>{item.label}</span>
            </NavLink>
          );
        })}
      </nav>

      <div
        style={{
          position: 'absolute',
          bottom: 24,
          left: 24,
          right: 24,
          padding: 12,
          borderRadius: 12,
          background: 'rgba(16, 185, 129, 0.1)',
          border: '1px solid rgba(16, 185, 129, 0.2)',
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: 8, fontSize: '0.75rem', fontWeight: 600, color: 'var(--success)' }}>
          <span style={{ width: 8, height: 8, borderRadius: '50%', background: 'var(--success)', display: 'inline-block' }} />
          System Normal (16 tests passed)
        </div>
      </div>
    </aside>
  );
};
