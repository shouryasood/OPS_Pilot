import React, { useState } from 'react';
import { Filter, Calendar, Server, ShieldAlert, Clock, Package } from 'lucide-react';
import { useNavigate } from 'react-router-dom';

export interface FilterState {
  timeRange: '1h' | '6h' | '24h' | '7d';
  cluster: string;
  severity: string[];
  service: string;
  status: string;
}

interface FilterBarProps {
  onFilterChange: (filters: FilterState) => void;
  clusters?: string[];
  services?: string[];
}

export const FilterBar: React.FC<FilterBarProps> = ({ onFilterChange, clusters = ['all', 'kind-opspilot'], services = ['all', 'payment', 'auth', 'database'] }) => {
  const [filters, setFilters] = useState<FilterState>({
    timeRange: '24h',
    cluster: 'all',
    severity: [],
    service: 'all',
    status: '',
  });

  const updateFilters = (newFilters: Partial<FilterState>) => {
    const updated = { ...filters, ...newFilters };
    setFilters(updated);
    onFilterChange(updated);
  };

  return (
    <div className="glass" style={{ padding: '16px', display: 'flex', flexWrap: 'wrap', gap: '16px', alignItems: 'center', marginBottom: '24px' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: 'var(--text-secondary)' }}>
        <Filter size={18} />
        <span style={{ fontWeight: 600, fontSize: '0.875rem' }}>Filters:</span>
      </div>

      {/* Time Range */}
      <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
        <Calendar size={16} />
        <div className="filter-select-wrapper">
          <select value={filters.timeRange} onChange={(e) => updateFilters({ timeRange: e.target.value as any })} style={{ background: 'transparent', color: 'var(--text-primary)', border: '1px solid var(--card-border)', borderRadius: '4px', padding: '6px 28px 6px 10px', minWidth: '120px' }}>
            <option value="1h">Last 1 Hour</option>
            <option value="6h">Last 6 Hours</option>
            <option value="24h">Last 24 Hours</option>
            <option value="7d">Last 7 Days</option>
          </select>
        </div>
      </div>

      {/* Cluster */}
      <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
        <Server size={16} />
        <div className="filter-select-wrapper">
          <select value={filters.cluster} onChange={(e) => updateFilters({ cluster: e.target.value })} style={{ background: 'transparent', color: 'var(--text-primary)', border: '1px solid var(--card-border)', borderRadius: '4px', padding: '6px 28px 6px 10px', minWidth: '140px' }}>
            {clusters.map(cluster => (
              <option key={cluster} value={cluster}>{cluster === 'all' ? 'All Clusters' : cluster}</option>
            ))}
          </select>
        </div>
      </div>

      {/* Service */}
      <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
        <Package size={16} />
        <div className="filter-select-wrapper">
          <select value={filters.service} onChange={(e) => updateFilters({ service: e.target.value })} style={{ background: 'transparent', color: 'var(--text-primary)', border: '1px solid var(--card-border)', borderRadius: '4px', padding: '6px 28px 6px 10px', minWidth: '140px' }}>
            {services.map(service => (
              <option key={service} value={service}>{service === 'all' ? 'All Services' : service}</option>
            ))}
          </select>
        </div>
      </div>

      {/* Severity */}
      <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
        <ShieldAlert size={16} />
        <div className="filter-select-wrapper">
          <select multiple value={filters.severity} onChange={(e) => updateFilters({ severity: Array.from(e.target.selectedOptions, option => option.value) })} style={{ background: 'transparent', color: 'var(--text-primary)', border: '1px solid var(--card-border)', borderRadius: '4px', padding: '6px 28px 6px 10px', minHeight: '36px', minWidth: '180px' }}>
            <option value="">All Severity</option>
            <option value="SEV1">Critical (SEV1)</option>
            <option value="SEV2">High (SEV2)</option>
            <option value="SEV3">Medium (SEV3)</option>
            <option value="SEV4">Low (SEV4)</option>
          </select>
        </div>
      </div>

      {/* Status */}
      <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
        <Clock size={16} />
        <div className="filter-select-wrapper">
          <select value={filters.status} onChange={(e) => updateFilters({ status: e.target.value })} style={{ background: 'transparent', color: 'var(--text-primary)', border: '1px solid var(--card-border)', borderRadius: '4px', padding: '6px 28px 6px 10px', minWidth: '140px' }}>
            <option value="">All Status</option>
            <option value="DETECTED">Detected</option>
            <option value="ACKNOWLEDGED">Acknowledged</option>
            <option value="INVESTIGATING">Investigating</option>
            <option value="AWAITING_APPROVAL">Awaiting Approval</option>
            <option value="APPROVED">Approved</option>
            <option value="REMEDIATING">Remediating</option>
            <option value="VERIFYING">Verifying</option>
            <option value="RESOLVED">Resolved</option>
          </select>
        </div>
      </div>
    </div>
  );
};
