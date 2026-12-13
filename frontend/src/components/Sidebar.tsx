import React from 'react';
import { NavLink } from 'react-router-dom';
import {
  LayoutDashboard,
  Activity,
  BookOpen,
  Server,
  Settings,
  ShieldCheck,
  Chip,
  Layers,
  HardDrive,
  Sliders,
} from 'lucide-react';

const SidebarItem: React.FC<{
  to: string;
  label: string;
  icon: React.ElementType;
  category: string;
  active?: boolean;
}> = ({ to, label, icon: Icon, category, active }) => {
  const categoryColors: Record<string, string> = {
    'platform': 'var(--cat-platform)',
    'incident': 'var(--cat-people)',
    'mcp': 'var(--cat-ai)',
    'observability': 'var(--cat-observability)',
    'data': 'var(--cat-data)',
    'safety': 'var(--cat-safety)',
    'infra': 'var(--cat-infra)',
  };

  return (
    <NavLink to={to} style={{
      display: 'flex',
      alignItems: 'center',
      gap: '12px',
      padding: '10px 16px',
      borderRadius: '8px',
      marginBottom: '4px',
      background: active ? 'var(--glass-bg-hover)' : 'transparent',
      color: active ? 'var(--text-primary)' : 'var(--text-secondary)',
      textDecoration: 'none',
    }}>
      <Icon size={20} style={{ color: categoryColors[category] }} />
      <span style={{ fontSize: '0.875rem', fontWeight: 500 }}>{label}</span>
    </NavLink>
  );
};

export const Sidebar: React.FC = () => {
  const currentPath = window.location.pathname;

  return (
    <nav className="glass"
         style={{
           position: 'sticky',
           top: '80px',
           height: 'calc(100vh - 80px)',
           padding: '20px',
           display: 'flex',
           flexDirection: 'column',
           gap: '24px',
           borderRadius: '16px',
         }}>
      <div>
        <h3 style={{ fontSize: '0.75rem', fontWeight: 700, color: 'var(--text-secondary)', marginBottom: '8px' }}>
          NAVIGATION
        </h3>
        <SidebarItem
          to="/"
          label="Overview"
          icon={LayoutDashboard}
          category="platform"
          active={currentPath === '/'}
        />
        <SidebarItem
          to="/incidents"
          label="Incidents & Lifecycle"
          icon={Activity}
          category="incident"
          active={currentPath === '/incidents'}
        />
        <SidebarItem
          to="/investigations"
          label="Investigation & Runbooks"
          icon={BookOpen}
          category="mcp"
          active={currentPath === '/investigations'}
        />
        <SidebarItem
          to="/mcp"
          label="MCP & Tool Registry"
          icon={Server}
          category="observability"
          active={currentPath === '/mcp'}
        />
        <SidebarItem
          to="/remediation"
          label="Remediation & Approvals"
          icon={ShieldCheck}
          category="safety"
          active={currentPath === '/remediation'}
        />
        <SidebarItem
          to="/topology"
          label="Topology & Readiness"
          icon={Chip}
          category="infra"
          active={currentPath === '/topology'}
        />
        <SidebarItem
          to="/settings"
          label="Settings"
          icon={Settings}
          category="platform"
          active={currentPath === '/settings'}
        />
      </div>

      <div>
        <h3 style={{ fontSize: '0.75rem', fontWeight: 700, color: 'var(--text-secondary)', marginBottom: '8px' }}>
          SYSTEM STATUS
        </h3>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
          <div style={{
            display: 'flex',
            alignItems: 'center',
            gap: '8px',
            padding: '12px',
            background: 'var(--glass-bg-hover)',
            borderRadius: '8px',
          }}>
            <HardDrive size={18} style={{ color: 'var(--cat-data)' }} />
            <span style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>
              Local kind Cluster
            </span>
          </div>
          <div style={{
            display: 'flex',
            alignItems: 'center',
            gap: '8px',
            padding: '12px',
            background: 'var(--glass-bg-hover)',
            borderRadius: '8px',
            marginTop: '8px',
          }}>
            <Layers size={18} style={{ color: 'var(--cat-ai)' }} />
            <span style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>
              Claude API
            </span>
          </div>
          <div style={{
            display: 'flex',
            alignItems: 'center',
            gap: '8px',
            padding: '12px',
            background: 'var(--glass-bg-hover)',
            borderRadius: '8px',
            marginTop: '8px',
          }}>
            <Sliders size={18} style={{ color: 'var(--accent-primary)' }} />
            <span style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>
              Theme: <strong>Dark</strong> (Auto)
            </span>
          </div>
        </div>
      </div>
    </nav>
  );
};
