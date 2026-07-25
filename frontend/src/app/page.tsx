'use client';

import React from 'react';
import { AlertQueue } from '@/components/alert-queue';
import { fetchAlerts } from '@/lib/api';
import { Alert } from '@/lib/types';
import { ShieldCheck, AlertTriangle, Cpu, Layers } from 'lucide-react';

export default function SOCDashboardPage() {
  const [alerts, setAlerts] = React.useState<Alert[]>([]);
  const [total, setTotal] = React.useState<number>(0);
  const [loading, setLoading] = React.useState<boolean>(true);

  const loadAlerts = React.useCallback(async () => {
    setLoading(true);
    try {
      const data = await fetchAlerts(0.0);
      setAlerts(data.alerts);
      setTotal(data.total);
    } catch (e) {
      console.error('Failed to load alerts:', e);
    } finally {
      setLoading(false);
    }
  }, []);

  React.useEffect(() => {
    loadAlerts();
  }, [loadAlerts]);

  const criticalCount = alerts.filter((a: Alert) => a.risk_score >= 85).length;
  const highCount = alerts.filter((a: Alert) => a.risk_score >= 70 && a.risk_score < 85).length;

  return (
    <div className="space-y-6">
      {/* Metrics Banner */}
      <div className="grid grid-cols-4 gap-4">
        <div className="rounded-lg border border-surface-border bg-surface p-4">
          <div className="flex items-center justify-between text-xs font-mono text-gray-400">
            <span>TOTAL FLAGGED ALERTS</span>
            <ShieldCheck className="h-4 w-4 text-blue-400" />
          </div>
          <div className="mt-2 text-2xl font-bold font-mono text-white">{total}</div>
          <div className="text-[11px] text-gray-500 mt-1">Locked to ~1.0% Analyst Budget</div>
        </div>

        <div className="rounded-lg border border-surface-border bg-surface p-4">
          <div className="flex items-center justify-between text-xs font-mono text-gray-400">
            <span>CRITICAL SEVERITY</span>
            <AlertTriangle className="h-4 w-4 text-red-400" />
          </div>
          <div className="mt-2 text-2xl font-bold font-mono text-red-400">{criticalCount}</div>
          <div className="text-[11px] text-gray-500 mt-1">Risk Score &ge; 85.0</div>
        </div>

        <div className="rounded-lg border border-surface-border bg-surface p-4">
          <div className="flex items-center justify-between text-xs font-mono text-gray-400">
            <span>HIGH SEVERITY</span>
            <AlertTriangle className="h-4 w-4 text-amber-400" />
          </div>
          <div className="mt-2 text-2xl font-bold font-mono text-amber-400">{highCount}</div>
          <div className="text-[11px] text-gray-500 mt-1">70.0 &le; Risk Score &lt; 85.0</div>
        </div>

        <div className="rounded-lg border border-surface-border bg-surface p-4">
          <div className="flex items-center justify-between text-xs font-mono text-gray-400">
            <span>ACTIVE ML ENGINE</span>
            <Cpu className="h-4 w-4 text-emerald-400" />
          </div>
          <div className="mt-2 text-sm font-bold font-mono text-emerald-400 flex items-center space-x-1">
            <Layers className="h-4 w-4 mr-1" />
            <span>Dual-Tier (IForest + GRU)</span>
          </div>
          <div className="text-[11px] text-gray-500 mt-1">SHAP + LLM Brief Active</div>
        </div>
      </div>

      {/* Main Alert Queue Table & Inspection Panel */}
      {loading ? (
        <div className="rounded-lg border border-surface-border bg-surface p-12 text-center text-gray-400 font-mono text-sm">
          Loading SOC Alert Queue...
        </div>
      ) : (
        <AlertQueue initialAlerts={alerts} onRefresh={loadAlerts} />
      )}
    </div>
  );
}
