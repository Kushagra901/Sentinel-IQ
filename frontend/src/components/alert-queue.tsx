'use client';

import React from 'react';
import Link from 'next/link';
import { Alert } from '@/lib/types';
import { RiskScoreBadge } from './risk-score-badge';
import { AnalystBriefCard } from './analyst-brief-card';
import { FeatureAttributionChart } from './feature-attribution-chart';
import { ChevronRight, ShieldAlert, Filter, RefreshCw, UserCheck, ArrowRight } from 'lucide-react';
import { triggerDataGeneration, triggerDetectionRun } from '@/lib/api';

interface AlertQueueProps {
  initialAlerts: Alert[];
  onRefresh: () => void;
}

function getSeverityClass(score: number) {
  if (score >= 85) return 'alert-card-critical';
  if (score >= 70) return 'alert-card-high';
  if (score >= 50) return 'alert-card-medium';
  return 'alert-card-low';
}

function getStatusBadge(status: string) {
  const map: Record<string, string> = {
    OPEN: 'bg-blue-500/10 text-blue-400 border-blue-500/20',
    ACCEPTED: 'bg-emerald-500/10 text-emerald-400 border-emerald-500/20',
    REJECTED: 'bg-red-500/10 text-red-400 border-red-500/20',
    INVESTIGATING: 'bg-amber-500/10 text-amber-400 border-amber-500/20',
  };
  return map[status] || map.OPEN;
}

export function AlertQueue({ initialAlerts, onRefresh }: AlertQueueProps) {
  const [alerts, setAlerts] = React.useState<Alert[]>(initialAlerts);
  const [selectedAlertId, setSelectedAlertId] = React.useState<string | null>(
    initialAlerts.length > 0 ? initialAlerts[0].alert_id : null
  );
  const [isProcessing, setIsProcessing] = React.useState(false);
  const [filterStatus, setFilterStatus] = React.useState<string>('ALL');

  React.useEffect(() => {
    setAlerts(initialAlerts);
    if (!selectedAlertId && initialAlerts.length > 0) {
      setSelectedAlertId(initialAlerts[0].alert_id);
    }
  }, [initialAlerts]);

  const selectedAlert = alerts.find((a: Alert) => a.alert_id === selectedAlertId) || alerts[0];

  const handleSimulateAndDetect = async () => {
    setIsProcessing(true);
    try {
      await triggerDataGeneration(100, 3000);
      await triggerDetectionRun();
      onRefresh();
    } catch (e: any) {
      console.error('Simulation error:', e);
    } finally {
      setIsProcessing(false);
    }
  };

  const filteredAlerts = alerts.filter((a: Alert) => {
    if (filterStatus === 'ALL') return true;
    return a.status === filterStatus;
  });

  return (
    <div className="space-y-5">
      {/* Controls Bar */}
      <div className="glass-card-static flex items-center justify-between px-5 py-3.5">
        <div className="flex items-center gap-3">
          <div className="rounded-lg bg-red-500/10 p-2">
            <ShieldAlert className="h-4 w-4 text-red-400" />
          </div>
          <div>
            <h2 className="text-sm font-semibold text-white tracking-tight">
              Ranked SOC Alert Queue
            </h2>
            <p className="text-[11px] text-slate-500 mt-0.5">
              {filteredAlerts.length} alerts flagged for investigation
            </p>
          </div>
        </div>

        <div className="flex items-center gap-3">
          {/* Filter dropdown */}
          <div className="flex items-center gap-2 rounded-lg bg-white/[0.04] border border-white/[0.06] px-3 py-2 text-xs">
            <Filter className="h-3.5 w-3.5 text-slate-500" />
            <select
              value={filterStatus}
              onChange={(e) => setFilterStatus(e.target.value)}
              className="bg-transparent border-none text-xs focus:outline-none text-slate-300 cursor-pointer"
            >
              <option value="ALL">All Alerts</option>
              <option value="OPEN">Open</option>
              <option value="ACCEPTED">Accepted TP</option>
              <option value="REJECTED">Dismissed FP</option>
            </select>
          </div>

          {/* Simulate button */}
          <button
            onClick={handleSimulateAndDetect}
            disabled={isProcessing}
            className="flex items-center gap-2 rounded-lg bg-gradient-to-r from-blue-600 to-violet-600 px-4 py-2 text-xs font-semibold text-white shadow-lg shadow-blue-500/20 hover:shadow-blue-500/30 hover:brightness-110 transition-all duration-200 disabled:opacity-50"
          >
            <RefreshCw className={`h-3.5 w-3.5 ${isProcessing ? 'animate-spin' : ''}`} />
            <span>{isProcessing ? 'Processing...' : 'Simulate & Detect'}</span>
          </button>
        </div>
      </div>

      {/* Main Layout */}
      {filteredAlerts.length === 0 ? (
        <div className="glass-card-static p-16 text-center">
          <div className="mx-auto h-16 w-16 rounded-2xl bg-slate-800/50 flex items-center justify-center mb-4">
            <ShieldAlert className="h-8 w-8 text-slate-600" />
          </div>
          <p className="text-base font-semibold text-slate-300">No Security Alerts Flagged</p>
          <p className="text-sm text-slate-500 mt-2 max-w-md mx-auto">
            Click &quot;Simulate &amp; Detect&quot; above to generate access logs and execute the UEBA detection pipeline.
          </p>
        </div>
      ) : (
        <div className="grid grid-cols-12 gap-5">
          {/* Left: Alert List */}
          <div className="col-span-5 space-y-2 max-h-[780px] overflow-y-auto pr-1">
            {filteredAlerts.map((alt: Alert, idx: number) => {
              const isSelected = selectedAlert && selectedAlert.alert_id === alt.alert_id;
              return (
                <div
                  key={alt.alert_id}
                  onClick={() => setSelectedAlertId(alt.alert_id)}
                  className={`cursor-pointer rounded-xl border p-4 transition-all duration-200 animate-fade-in-up ${getSeverityClass(alt.risk_score)} ${
                    isSelected
                      ? 'border-blue-500/40 bg-blue-500/[0.06] shadow-glow-blue'
                      : 'border-white/[0.06] bg-white/[0.02] hover:bg-white/[0.04] hover:border-white/[0.1]'
                  }`}
                  style={{ animationDelay: `${idx * 40}ms` }}
                >
                  {/* Top row */}
                  <div className="flex items-start justify-between">
                    <div className="space-y-1">
                      <div className="flex items-center gap-2">
                        <span className="font-mono text-sm font-bold text-white">{alt.entity_id}</span>
                        <span className="text-[10px] text-slate-500 font-mono">
                          {new Date(alt.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                        </span>
                      </div>
                      <p className="text-xs font-medium text-slate-300">{alt.anomaly_type}</p>
                    </div>
                    <RiskScoreBadge score={alt.risk_score} />
                  </div>

                  {/* Bottom row */}
                  <div className="mt-3 flex items-center justify-between pt-3 border-t border-white/[0.04]">
                    <span className={`inline-flex items-center rounded-md border px-2 py-0.5 text-[10px] font-medium ${getStatusBadge(alt.status)}`}>
                      {alt.status}
                    </span>
                    <span className="flex items-center gap-1 text-[11px] text-blue-400 font-medium hover:text-blue-300 transition-colors">
                      Inspect <ChevronRight className="h-3 w-3" />
                    </span>
                  </div>
                </div>
              );
            })}
          </div>

          {/* Right: Detail Panel */}
          {selectedAlert && (
            <div className="col-span-7 space-y-5">
              {/* Header Card */}
              <div className="glass-card-static p-5">
                <div className="flex items-start justify-between pb-4 border-b border-white/[0.06]">
                  <div className="space-y-2">
                    <div className="flex items-center gap-3">
                      <h3 className="text-lg font-bold text-white tracking-tight">{selectedAlert.entity_id}</h3>
                      <Link
                        href={`/entities/${selectedAlert.entity_id}`}
                        className="inline-flex items-center gap-1.5 text-xs text-blue-400 hover:text-blue-300 font-medium bg-blue-500/[0.08] hover:bg-blue-500/[0.12] px-2.5 py-1 rounded-lg border border-blue-500/20 transition-all"
                      >
                        <UserCheck className="h-3 w-3" />
                        View Timeline
                        <ArrowRight className="h-3 w-3" />
                      </Link>
                    </div>
                    <p className="text-xs text-slate-500">
                      Flagged on {new Date(selectedAlert.timestamp).toLocaleString()}
                    </p>
                  </div>
                  <RiskScoreBadge score={selectedAlert.risk_score} size="md" />
                </div>

                {/* Meta grid */}
                <div className="mt-4 grid grid-cols-2 gap-3">
                  <div className="rounded-lg bg-white/[0.03] border border-white/[0.05] p-3.5">
                    <div className="text-[10px] font-medium tracking-wider text-slate-500 uppercase">Anomaly Category</div>
                    <div className="mt-1.5 text-sm font-bold text-red-400">{selectedAlert.anomaly_type}</div>
                  </div>
                  <div className="rounded-lg bg-white/[0.03] border border-white/[0.05] p-3.5">
                    <div className="text-[10px] font-medium tracking-wider text-slate-500 uppercase">Model Breakdown</div>
                    <div className="mt-1.5 text-sm font-semibold text-slate-200 font-mono">
                      T0: {selectedAlert.tier0_score.toFixed(1)}
                      <span className="text-slate-600 mx-2">|</span>
                      T1: {selectedAlert.tier1_score ? selectedAlert.tier1_score.toFixed(1) : 'N/A'}
                    </div>
                  </div>
                </div>
              </div>

              {/* LLM Brief */}
              <AnalystBriefCard
                alertId={selectedAlert.alert_id}
                briefText={selectedAlert.llm_brief}
                status={selectedAlert.status}
                onFeedbackSubmitted={onRefresh}
              />

              {/* SHAP Chart */}
              <FeatureAttributionChart factors={selectedAlert.primary_factors} />
            </div>
          )}
        </div>
      )}
    </div>
  );
}
