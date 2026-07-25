'use client';

import React from 'react';
import Link from 'next/link';
import { Alert } from '@/lib/types';
import { RiskScoreBadge } from './risk-score-badge';
import { AnalystBriefCard } from './analyst-brief-card';
import { FeatureAttributionChart } from './feature-attribution-chart';
import { ChevronRight, ShieldAlert, Filter, RefreshCw, UserCheck } from 'lucide-react';
import { triggerDataGeneration, triggerDetectionRun } from '@/lib/api';

interface AlertQueueProps {
  initialAlerts: Alert[];
  onRefresh: () => void;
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
    <div className="space-y-4">
      {/* Controls Bar */}
      <div className="flex items-center justify-between rounded-lg border border-surface-border bg-surface px-4 py-3">
        <div className="flex items-center space-x-3">
          <ShieldAlert className="h-5 w-5 text-red-500" />
          <h2 className="text-sm font-semibold text-white font-mono uppercase tracking-wide">
            Ranked SOC Alert Queue ({filteredAlerts.length} Flagged)
          </h2>
        </div>

        <div className="flex items-center space-x-3 text-xs">
          <div className="flex items-center space-x-1 border border-surface-border rounded bg-gray-900 px-2 py-1 text-gray-300">
            <Filter className="h-3.5 w-3.5 text-gray-400" />
            <select
              value={filterStatus}
              onChange={(e) => setFilterStatus(e.target.value)}
              className="bg-transparent border-none text-xs focus:outline-none text-gray-200"
            >
              <option value="ALL">All Alerts</option>
              <option value="OPEN">Open</option>
              <option value="ACCEPTED">Accepted TP</option>
              <option value="REJECTED">Dismissed FP</option>
            </select>
          </div>

          <button
            onClick={handleSimulateAndDetect}
            disabled={isProcessing}
            className="flex items-center space-x-1.5 rounded border border-blue-700 bg-blue-950/80 px-3 py-1.5 font-medium text-blue-300 hover:bg-blue-900 transition-colors"
          >
            <RefreshCw className={`h-3.5 w-3.5 ${isProcessing ? 'animate-spin' : ''}`} />
            <span>{isProcessing ? 'Processing Pipeline...' : 'Simulate & Run Detect'}</span>
          </button>
        </div>
      </div>

      {/* Main Alert Inspection Layout */}
      {filteredAlerts.length === 0 ? (
        <div className="rounded-lg border border-surface-border bg-surface p-12 text-center text-gray-400">
          <ShieldAlert className="mx-auto h-12 w-12 text-gray-600 mb-3" />
          <p className="text-base font-semibold text-gray-300">No Security Alerts Flagged</p>
          <p className="text-xs text-gray-500 mt-1">Click &quot;Simulate & Run Detect&quot; above to generate access logs and execute the UEBA pipeline.</p>
        </div>
      ) : (
        <div className="grid grid-cols-12 gap-4">
          {/* Left: Ranked Alert List (5 cols) */}
          <div className="col-span-5 space-y-2.5 max-h-[750px] overflow-y-auto pr-1">
            {filteredAlerts.map((alt: Alert) => {
              const isSelected = selectedAlert && selectedAlert.alert_id === alt.alert_id;
              return (
                <div
                  key={alt.alert_id}
                  onClick={() => setSelectedAlertId(alt.alert_id)}
                  className={`cursor-pointer rounded-lg border p-3.5 transition-all ${
                    isSelected
                      ? 'border-blue-500/80 bg-blue-950/20 shadow-md shadow-blue-950/40'
                      : 'border-surface-border bg-surface hover:border-gray-700'
                  }`}
                >
                  <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-2">
                      <span className="font-mono text-xs font-bold text-white">{alt.entity_id}</span>
                      <span className="text-[10px] uppercase font-mono text-gray-400">
                        {new Date(alt.timestamp).toLocaleTimeString()}
                      </span>
                    </div>
                    <RiskScoreBadge score={alt.risk_score} />
                  </div>

                  <div className="mt-2 text-xs font-semibold text-gray-200">
                    {alt.anomaly_type}
                  </div>

                  <div className="mt-2 flex items-center justify-between text-[11px] font-mono text-gray-400 pt-2 border-t border-surface-border/60">
                    <div>
                      STATUS: <span className="text-gray-200 font-medium">{alt.status}</span>
                    </div>
                    <div className="flex items-center text-blue-400 hover:underline">
                      <span>Inspect</span>
                      <ChevronRight className="h-3 w-3 ml-0.5" />
                    </div>
                  </div>
                </div>
              );
            })}
          </div>

          {/* Right: Detailed Inspection Panel (7 cols) */}
          {selectedAlert && (
            <div className="col-span-7 space-y-4">
              {/* Header Card */}
              <div className="rounded-lg border border-surface-border bg-surface p-4 text-gray-200">
                <div className="flex items-center justify-between border-b border-surface-border pb-3">
                  <div>
                    <div className="flex items-center space-x-2">
                      <h3 className="text-base font-bold text-white font-mono">{selectedAlert.entity_id}</h3>
                      <Link
                        href={`/entities/${selectedAlert.entity_id}`}
                        className="flex items-center space-x-1 text-xs text-blue-400 hover:underline font-mono bg-blue-950/50 px-2 py-0.5 rounded border border-blue-800/40"
                      >
                        <UserCheck className="h-3 w-3" />
                        <span>View Entity Timeline</span>
                      </Link>
                    </div>
                    <p className="text-xs text-gray-400 mt-0.5">
                      Flagged on {new Date(selectedAlert.timestamp).toLocaleString()}
                    </p>
                  </div>

                  <RiskScoreBadge score={selectedAlert.risk_score} />
                </div>

                <div className="mt-3 grid grid-cols-2 gap-3 text-xs font-mono">
                  <div className="bg-gray-900/60 p-2.5 rounded border border-gray-800">
                    <div className="text-gray-400 text-[10px]">ANOMALY CATEGORY</div>
                    <div className="text-red-400 font-bold mt-0.5">{selectedAlert.anomaly_type}</div>
                  </div>

                  <div className="bg-gray-900/60 p-2.5 rounded border border-gray-800">
                    <div className="text-gray-400 text-[10px]">MODEL BREAKDOWN</div>
                    <div className="text-gray-200 font-bold mt-0.5">
                      T0 Baseline: {selectedAlert.tier0_score.toFixed(1)} | T1 GRU: {selectedAlert.tier1_score ? selectedAlert.tier1_score.toFixed(1) : 'N/A'}
                    </div>
                  </div>
                </div>
              </div>

              {/* LLM Brief Card */}
              <AnalystBriefCard
                alertId={selectedAlert.alert_id}
                briefText={selectedAlert.llm_brief}
                status={selectedAlert.status}
                onFeedbackSubmitted={onRefresh}
              />

              {/* SHAP Factor Attribution Chart */}
              <FeatureAttributionChart factors={selectedAlert.primary_factors} />
            </div>
          )}
        </div>
      )}
    </div>
  );
}
