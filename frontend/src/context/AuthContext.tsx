import React, { createContext, useContext, useState } from 'react';

export interface OperatorSession {
  id: string;
  name: string;
  email: string;
  role: 'sre' | 'incident_commander' | 'admin' | 'viewer';
  authenticated: boolean;
}

interface AuthContextType {
  operator: OperatorSession;
  login: (name: string, role: OperatorSession['role']) => void;
  logout: () => void;
  canApproveRemediation: boolean;
}

const DEFAULT_OPERATOR: OperatorSession = {
  id: 'op-sre-01',
  name: 'sre-oncall',
  email: 'sre-oncall@opspilot.local',
  role: 'sre',
  authenticated: true,
};

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [operator, setOperator] = useState<OperatorSession>(() => {
    const stored = localStorage.getItem('opspilot-operator');
    if (stored) {
      try {
        return JSON.parse(stored) as OperatorSession;
      } catch {
        return DEFAULT_OPERATOR;
      }
    }
    return DEFAULT_OPERATOR;
  });

  const login = (name: string, role: OperatorSession['role']) => {
    const next: OperatorSession = {
      id: `op-${name.toLowerCase().replace(/[^a-z0-9]/g, '-')}`,
      name: name.trim() || 'sre-oncall',
      email: `${name.trim().toLowerCase() || 'sre'}@opspilot.local`,
      role,
      authenticated: true,
    };
    setOperator(next);
    localStorage.setItem('opspilot-operator', JSON.stringify(next));
  };

  const logout = () => {
    const unauth: OperatorSession = {
      ...operator,
      authenticated: false,
    };
    setOperator(unauth);
    localStorage.setItem('opspilot-operator', JSON.stringify(unauth));
  };

  const canApproveRemediation =
    operator.authenticated &&
    ['sre', 'incident_commander', 'admin'].includes(operator.role);

  return (
    <AuthContext.Provider value={{ operator, login, logout, canApproveRemediation }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used within an AuthProvider');
  return ctx;
};
