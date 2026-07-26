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

  const stats = [
    {
      label: 'Total Flagged Alerts',
      value: total,
      sub: 'Locked to ~1.0% Analyst Budget',
      icon: ShieldCheck,
      iconColor: 'text-blue-400',
      valueColor: 'text-white',
      accent: 'stat-card--blue',
    },
    {
      label: 'Critical Severity',
      value: criticalCount,
      sub: 'Risk Score ≥ 85.0',
      icon: AlertTriangle,
      iconColor: 'text-red-400',
      valueColor: 'text-red-400',
      accent: 'stat-card--red',
    },
    {
      label: 'High Severity',
      value: highCount,
      sub: '70.0 ≤ Risk Score < 85.0',
      icon: AlertTriangle,
      iconColor: 'text-amber-400',
      valueColor: 'text-amber-400',
      accent: 'stat-card--amber',
    },
    {
      label: 'Active ML Engine',
      value: null,
      sub: 'SHAP + LLM Brief Active',
      icon: Cpu,
      iconColor: 'text-emerald-400',
      valueColor: 'text-emerald-400',
      accent: 'stat-card--emerald',
      custom: (
        <div className="mt-3 flex items-center gap-2 text-sm font-semibold text-emerald-400">
          <Layers className="h-4 w-4" />
          <span>Dual-Tier (IForest + GRU)</span>
        </div>
      ),
    },
  ];

  return (
    <div className="space-y-8">
      {/* Metrics Banner */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {stats.map((s, i) => {
          const Icon = s.icon;
          return (
            <div
              key={i}
              className={`glass-card-static stat-card ${s.accent} p-5 animate-fade-in-up`}
              style={{ animationDelay: `${i * 80}ms` }}
            >
              <div className="flex items-center justify-between">
                <span className="text-[11px] font-medium tracking-wider text-slate-400 uppercase">{s.label}</span>
                <div className={`rounded-lg bg-white/[0.04] p-2 ${s.iconColor}`}>
                  <Icon className="h-4 w-4" />
                </div>
              </div>

              {s.custom ? (
                s.custom
              ) : (
                <div className={`mt-3 text-3xl font-bold font-mono tracking-tight ${s.valueColor}`}>
                  {s.value}
                </div>
              )}

              <div className="mt-2 text-[11px] text-slate-500">{s.sub}</div>
            </div>
          );
        })}
      </div>

      {/* Main Alert Queue */}
      {loading ? (
        <div className="glass-card-static p-16 text-center">
          <div className="inline-flex items-center gap-3 text-slate-400">
            <div className="h-5 w-5 border-2 border-slate-600 border-t-blue-400 rounded-full animate-spin" />
            <span className="text-sm font-medium">Loading SOC Alert Queue...</span>
          </div>
        </div>
      ) : (
        <AlertQueue initialAlerts={alerts} onRefresh={loadAlerts} />
      )}
    </div>
  );
}
