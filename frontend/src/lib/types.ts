export interface FactorAttribution {
  feature: string;
  attribution: number;
  value: any;
}

export interface Alert {
  alert_id: string;
  entity_id: string;
  timestamp: string;
  risk_score: number;
  anomaly_type: string;
  tier0_score: number;
  tier1_score?: number;
  primary_factors: FactorAttribution[];
  llm_brief: string;
  status: 'OPEN' | 'INVESTIGATING' | 'ACCEPTED' | 'REJECTED';
}

export interface AccessLog {
  log_id: string;
  timestamp: string;
  source_ip: string;
  geo_location: string;
  resource_accessed: string;
  auth_method: string;
  session_duration: number;
  command_sequence: string[];
  status: string;
}

export interface EntityHistory {
  entity: {
    entity_id: string;
    entity_type: string;
    department?: string;
    risk_baseline: number;
    is_cold_start: boolean;
  };
  logs_count: number;
  access_timeline: AccessLog[];
  past_alerts: Array<{
    alert_id: string;
    timestamp: string;
    risk_score: number;
    anomaly_type: string;
    status: string;
  }>;
}

export interface PrCurvePoint {
  threshold: number;
  precision: number;
  recall: number;
}

export interface ConfusionMatrixItem {
  category: string;
  true_positives: number;
  false_positives: number;
  total_alerts: number;
  accuracy_pct: number;
}

export interface MetricsSummary {
  total_access_logs: number;
  total_entities_monitored: number;
  total_alerts_generated: number;
  alert_budget_rate_pct: number;
  target_alert_budget_pct: number;
  feedback_counts: {
    accepted_true_positives: number;
    rejected_false_positives: number;
    open_investigations: number;
  };
  model_performance: {
    pr_auc: number;
    precision_at_1pct_budget: number;
    recall: number;
    false_positive_rate: number;
  };
  pr_curve?: PrCurvePoint[];
  confusion_matrix?: ConfusionMatrixItem[];
}
