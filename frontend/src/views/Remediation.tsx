import React, { useState } from 'react';
import { SEED_INCIDENTS } from '../api/seedData';

export const Remediation: React.FC = () => {
  const activeIncident = SEED_INCIDENTS[0];
  const [approvalStatus, setApprovalStatus] = useState(activeIncident.status);

  const handleApprove = () => {
    setApprovalStatus('APPROVED');
  };

  const handleReject = () => {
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

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '16px' }}>
        <div className="glass" style={{ padding: '16px' }}>
          <h4 style={{ fontSize: '0.875rem', fontWeight: 600, marginBottom: '8px' }}>Approval Controls</h4>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
            <button
              onClick={handleApprove}
              disabled={approvalStatus !== 'AWAITING_APPROVAL'}
              style={{ padding: '8px', borderRadius: '8px', background: 'var(--success)', color: '#fff', border: 'none', cursor: approvalStatus === 'AWAITING_APPROVAL' ? 'pointer' : 'not-allowed' }}
            >
              Approve
            </button>
            <button
              onClick={handleReject}
              disabled={approvalStatus !== 'AWAITING_APPROVAL'}
              style={{ padding: '8px', borderRadius: '8px', background: 'var(--cat-safety)', color: '#fff', border: 'none', cursor: approvalStatus === 'AWAITING_APPROVAL' ? 'pointer' : 'not-allowed' }}
            >
              Reject
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};
