import { Alert, EntityHistory, MetricsSummary } from './types';

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export async function fetchAlerts(minRisk: number = 0.0, status?: string): Promise<{ total: number; alerts: Alert[] }> {
  const params = new URLSearchParams();
  if (minRisk > 0) params.append('min_risk', minRisk.toString());
  if (status) params.append('status', status);
  
  const res = await fetch(`${API_BASE}/api/v1/alerts?${params.toString()}`, { cache: 'no-store' });
  if (!res.ok) throw new Error('Failed to fetch alerts queue');
  return res.json();
}

export async function fetchEntityHistory(entityId: string): Promise<EntityHistory> {
  const res = await fetch(`${API_BASE}/api/v1/entities/${entityId}/history`, { cache: 'no-store' });
  if (!res.ok) throw new Error('Failed to fetch entity history');
  return res.json();
}

export async function submitFeedback(alertId: string, analystId: string, action: 'ACCEPT_TRUE_POSITIVE' | 'REJECT_FALSE_POSITIVE', notes?: string) {
  const res = await fetch(`${API_BASE}/api/v1/alerts/${alertId}/feedback`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ analyst_id: analystId, action, notes }),
  });
  if (!res.ok) throw new Error('Failed to submit feedback');
  return res.json();
}

export async function fetchMetricsSummary(): Promise<MetricsSummary> {
  const res = await fetch(`${API_BASE}/api/v1/metrics/summary`, { cache: 'no-store' });
  if (!res.ok) throw new Error('Failed to fetch metrics summary');
  return res.json();
}

export async function triggerDataGeneration(numEntities: number = 100, numEvents: number = 5000) {
  const res = await fetch(`${API_BASE}/api/v1/data/generate`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ num_entities: numEntities, num_events: numEvents, attack_injection_rate: 0.02 }),
  });
  if (!res.ok) throw new Error('Failed to trigger data generation');
  return res.json();
}

export async function triggerDetectionRun() {
  const res = await fetch(`${API_BASE}/api/v1/detection/run?window_hours=24&tier=1`, { method: 'POST' });
  if (!res.ok) throw new Error('Failed to trigger detection pipeline');
  return res.json();
}
