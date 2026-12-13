export type LifecycleState =
  | 'DETECTED'
  | 'ACKNOWLEDGED'
  | 'INVESTIGATING'
  | 'ANALYSIS_COMPLETE'
  | 'AWAITING_APPROVAL'
  | 'APPROVED'
  | 'REMEDIATING'
  | 'VERIFYING'
  | 'RESOLVED'
  | 'CLOSED'
  | 'INVESTIGATION_FAILED'
  | 'REMEDIATION_FAILED'
  | 'REJECTED';

export type Severity = 'SEV1' | 'SEV2' | 'SEV3' | 'SEV4';
export type BackendSeverity = 'critical' | 'high' | 'medium' | 'low';

export interface EvidenceItem {
  id: string;
  kind: 'metrics' | 'logs' | 'kubernetes' | 'deployment' | 'runbook';
  source: string;
  query: string;
  timeWindow: string;
  timestamp: string;
  summary: string;
  category: 'observability' | 'infrastructure' | 'data' | 'platform' | 'ai';
}

export interface HypothesisItem {
  id: string;
  summary: string;
  confidence: 'High' | 'Medium' | 'Low';
  confidenceScore: number;
  supportingEvidenceIds: string[];
  state: 'proposed' | 'confirmed' | 'refuted';
}

export interface TimelineEvent {
  id: string;
  stage: LifecycleState | string;
  actor: string;
  action: string;
  timestamp: string;
  details: string;
  category: 'people' | 'platform' | 'ai' | 'observability' | 'data' | 'safety' | 'infrastructure';
}

export interface RemediationPlanItem {
  id: string;
  incidentId: string;
  actionType: 'kubernetes_rollout_restart' | 'kubernetes_scale_deployment';
  targetNamespace: string;
  targetResource: string;
  parameters: Record<string, unknown>;
  summary: string;
  payloadHash: string;
  preconditions: string[];
  rollbackPlan: string;
  status: 'proposed' | 'awaiting_approval' | 'approved' | 'rejected' | 'executed' | 'cancelled';
  approval?: {
    id: string;
    requestedBy: string;
    decidedBy?: string;
    approverRole?: string;
    decision: 'pending' | 'approved' | 'rejected';
    rationale?: string;
    expiresAt?: string;
    revokedAt?: string;
    payloadHash: string;
  };
  execution?: {
    id: string;
    idempotencyKey: string;
    status: 'queued' | 'running' | 'completed' | 'failed';
    executorIdentity: string;
    preState?: Record<string, unknown>;
    postState?: Record<string, unknown>;
    verification?: { healthy: boolean; method: string; details: string };
  };
}

export interface IncidentItem {
  id: string;
  dedupKey: string;
  title: string;
  description: string;
  service: string;
  environment: string;
  severity: Severity;
  backendSeverity: BackendSeverity;
  status: LifecycleState;
  alertOccurrences: number;
  createdAt: string;
  updatedAt: string;
  evidence: EvidenceItem[];
  hypotheses: HypothesisItem[];
  alternatives: string[];
  recommendations: string[];
  missingInformation: string[];
  remediation?: {
    action: string;
    target: string;
  };
  age?: string;
  idempotencyKey?: string;
  modelMetadata: {
    provider: string;
    model: string;
    promptVersion: string;
    inputTokens: number;
    outputTokens: number;
    estimatedCostUsd: number;
  };
  timeline: TimelineEvent[];
  remediationPlans: RemediationPlanItem[];
}

export interface RunbookItem {
  id: string;
  title: string;
  service: string;
  severity: string;
  version: string;
  source: string;
  author: string;
  estimatedResolutionMinutes: number;
  symptoms: string[];
  steps: { id: string; title: string; action: string }[];
}

export interface DeploymentCorrelationItem {
  id: string;
  repository: string;
  commitSha: string;
  author: string;
  message: string;
  deployedAt: string;
  minutesBeforeIncident: number;
  hypothesisNote: string;
}

export interface McpServerItem {
  name: string;
  transport: 'stdio';
  command: string;
  status: 'healthy' | 'degraded' | 'requires_config';
  rbacPolicy: string;
  allowedNamespaces: string[];
  timeoutSeconds: number;
  rateLimitPerMin: number;
  tools: {
    name: string;
    description: string;
    readOnly: boolean;
    inputSchema: string;
  }[];
}
