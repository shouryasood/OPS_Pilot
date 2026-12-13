import React, { useState } from 'react';
import { SEED_INCIDENTS } from '../api/seedData';
import { Clock, Filter, TrendingDown, CheckCircle2, User, Calendar } from 'lucide-react';

export const Remediation: React.FC = () => {
  const activeIncident = SEED_INCIDENTS[0];
  const [approvalStatus, setApprovalStatus] = useState(activeIncident.status);
  const [showApprovals, setShowApprovals] = useState(false);
  const [approvedItems, setApprovedItems] = useState<Array<{id: string, action: string | undefined, target: string | undefined, approver: string, time: string, status: string}>>([]);

  const handleApprove = () => {
    const newItem = {
      id: Date.now().toString(),
      action: activeIncident.remediation?.action,
      target: activeIncident.remediation?.target,
      approver: 'SRE Operator (you)',
      time: new Date().toLocaleString(),
      status: 'APPROVED',
    };
    setApprovedItems(prev => [...prev, newItem]);
    setApprovalStatus('APPROVED');
  };

  const handleReject = () => {
    const newItem = {
      id: Date.now().toString(),
      action: activeIncident.remediation?.action,
      target: activeIncident.remediation?.target,
      approver: 'SRE Operator (you)',
      time: new Date().toLocaleString(),
      status: 'REJECTED',
    };
    setApprovedItems(prev => [...prev, newItem]);
    setApprovalStatus('REJECTED');
  };

  return (
    <div style={{ padding: '24px' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
        <h2 style={{ fontSize: '1.5rem', fontWeight: 700 }}>Remediation & Approvals</h2>
        <div className="badge" style={{ padding: '6px 12px', borderRadius: '20px', fontSize: '0.75rem', fontWeight: 600, background: approvalStatus === 'AWAITING_APPROVAL' ? 'rgba(245, 158, 11, 0.15)' : approvalStatus === 'APPROVED' ? 'rgba(16, 185, 129, 0.1)' : 'rgba(211, 47, 47, 0.1)', color: approvalStatus === 'AWAITING_APPROVAL' ? 'var(--accent-primary)' : approvalStatus === 'APPROVED' ? 'var(--success)' : 'var(--cat-safety)' }}>
          {approvalStatus}
        </div>
      </div>

      <div className="glass" style={{ padding: '16px', marginBottom: '16px' }}>
        <h3 style={{ fontSize: '0.875rem', fontWeight: 600, marginBottom: '8px' }}>Remediation Proposal</h3>
        <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>
          <div style={{ marginBottom: '4px' }}><strong>Action:</strong> {activeIncident.remediation?.action}</div>
          <div style={{ marginBottom: '4px' }}><strong>Target:</strong> {activeIncident.remediation?.target}</div>
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
        {approvalStatus === 'AWAITING_APPROVAL' ? (
          <>
            <div className="glass" style={{ padding: '16px' }}>
              <h4 style={{ fontSize: '0.875rem', fontWeight: 600, marginBottom: '8px' }}>Approval Controls</h4>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
                <button
                  onClick={handleApprove}
                  disabled={approvalStatus !== 'AWAITING_APPROVAL'}
                  style={{ padding: '12px', borderRadius: '8px', background: approvalStatus === 'AWAITING_APPROVAL' ? 'var(--success)' : 'gray', color: '#fff', border: 'none', cursor: approvalStatus === 'AWAITING_APPROVAL' ? 'pointer' : 'not-allowed', fontWeight: 600 }}
                >
                  Approve
                </button>
                <button
                  onClick={handleReject}
                  disabled={approvalStatus !== 'AWAITING_APPROVAL'}
                  style={{ padding: '12px', borderRadius: '8px', background: approvalStatus === 'AWAITING_APPROVAL' ? 'var(--cat-safety)' : 'gray', color: '#fff', border: 'none', cursor: approvalStatus === 'AWAITING_APPROVAL' ? 'pointer' : 'not-allowed', fontWeight: 600 }}
                >
                  Reject
                </button>
              </div>
            </div>
            <div className="glass" style={{ padding: '16px' }}>
              <h4 style={{ fontSize: '0.875rem', fontWeight: 600, marginBottom: '8px' }}>Pending Incidents</h4>
              <div style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>
                {SEED_INCIDENTS.filter(inc => inc.status === 'AWAITING_APPROVAL').length} awaiting human approval
              </div>
              <div style={{ marginTop: '12px', display: 'flex', gap: '8px' }}>
                <Filter size={14} style={{ color: 'var(--text-secondary)' }} />
                <div className="filter-select-wrapper">
                  <select style={{ flex: 1, padding: '6px 28px 6px 10px', borderRadius: '6px', border: '1px solid var(--card-border)', background: 'transparent', color: 'var(--text-primary)', outline: 'none' }}>
                    <option value="all">Filter by severity</option>
                    <option value="SEV1">SEV1 - Critical</option>
                    <option value="SEV2">SEV2 - High</option>
                    <option value="SEV3">SEV3 - Medium</option>
                    <option value="SEV4">SEV4 - Low</option>
                  </select>
                </div>
              </div>
            </div>
          </>
        ) : (
          <div style={{ padding: '16px', background: approvalStatus === 'APPROVED' ? 'rgba(16, 185, 129, 0.05)' : 'rgba(211, 47, 47, 0.05)', borderRadius: '12px', border: `1px solid ${approvalStatus === 'APPROVED' ? 'var(--success)' : 'var(--cat-safety)'}20` }}>
            <p style={{ fontSize: '0.875rem', color: 'var(--text-secondary)', margin: 0 }}>
              {approvalStatus === 'APPROVED' ? 'Remediation has been approved and is being executed.' : 'Remediation has been rejected.'}
            </p>
            <div style={{ marginTop: '16px' }}>
              <button
                onClick={() => setShowApprovals(!showApprovals)}
                style={{
                  padding: '8px 16px',
                  borderRadius: '8px',
                  background: 'var(--accent-primary)',
                  color: '#fff',
                  border: 'none',
                  cursor: 'pointer',
                  fontSize: '0.875rem',
                  fontWeight: 600,
                }}
              >
                {showApprovals ? 'Hide Approvals' : 'View Approvals'}
              </button>
              {showApprovals && approvedItems.length > 0 && (
                <div className="glass" style={{ marginTop: '12px', padding: '16px', borderRadius: '8px' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '12px', borderBottom: '1px solid var(--card-border)', paddingBottom: '8px' }}>
                    <h4 style={{ fontSize: '0.875rem', fontWeight: 600, color: 'var(--text-primary)' }}>Approval History</h4>
                    <span style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>{approvedItems.length} record(s)</span>
                  </div>
                  <div style={{ maxHeight: '300px', overflowY: 'auto' }}>
                    {approvedItems.map((item) => (
                      <div key={item.id} style={{ display: 'flex', flexDirection: 'column', gap: '8px', padding: '12px', borderRadius: '6px', background: 'var(--glass-bg-hover)', marginBottom: '8px' }}>
                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                          <div style={{ fontWeight: 600, color: 'var(--text-primary)' }}>{item.action}</div>
                          <span style={{ fontSize: '0.7rem', padding: '2px 6px', borderRadius: '10px', background: item.status === 'APPROVED' ? 'rgba(16, 185, 129, 0.1)' : 'rgba(211, 47, 47, 0.1)', color: item.status === 'APPROVED' ? 'var(--success)' : 'var(--cat-safety)' }}>
                            {item.status}
                          </span>
                        </div>
                        <div style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>
                          <span><User size={14} style={{ marginRight: '6px', verticalAlign: 'middle' }} /> {item.approver}</span>
                          <span style={{ marginLeft: '16px' }}><Calendar size={14} style={{ marginRight: '6px', verticalAlign: 'middle' }} /> {item.time}</span>
                        </div>
                        <div style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>
                          Target: {item.target}
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
