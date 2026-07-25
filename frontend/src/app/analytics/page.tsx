'use client';

import React from 'react';
import { fetchMetricsSummary } from '@/lib/api';
import { MetricsSummary } from '@/lib/types';
import { BarChart3, ShieldCheck, CheckCircle2, XCircle, Sliders, Cpu } from 'lucide-react';

export default function AnalyticsPage() {
  const [metrics, setMetrics] = React.useState<MetricsSummary | null>(null);

  React.useEffect(() => {
    fetchMetricsSummary().then(setMetrics).catch(console.error);
  }, []);

  if (!metrics) {
    return (
      <div className="rounded-lg border border-surface-border bg-surface p-12 text-center text-gray-400 font-mono text-sm">
        Loading Model Evaluation Metrics...
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center space-x-3 border-b border-surface-border pb-4">
        <BarChart3 className="h-6 w-6 text-blue-400" />
        <div>
          <h1 className="text-xl font-bold text-white font-mono">Model Performance & Alert Budget Analytics</h1>
          <p className="text-xs text-gray-400">UEBA Anomaly Detector Evaluation, PR-AUC Metrics, and Analyst Feedback Audit</p>
        </div>
      </div>

      {/* Model Key Metrics Grid */}
      <div className="grid grid-cols-4 gap-4">
        <div className="rounded-lg border border-surface-border bg-surface p-4">
          <div className="text-xs font-mono text-gray-400">PR-AUC SCORE</div>
          <div className="mt-2 text-3xl font-bold font-mono text-emerald-400">{metrics.model_performance.pr_auc.toFixed(3)}</div>
          <div className="text-[11px] text-gray-500 mt-1">Imbalanced Label Precision-Recall Curve</div>
        </div>

        <div className="rounded-lg border border-surface-border bg-surface p-4">
          <div className="text-xs font-mono text-gray-400">PRECISION @ 1% BUDGET</div>
          <div className="mt-2 text-3xl font-bold font-mono text-blue-400">{metrics.model_performance.precision_at_1pct_budget.toFixed(1)}%</div>
          <div className="text-[11px] text-gray-500 mt-1">True Intrusion Rate in Top 1% Alerts</div>
        </div>

        <div className="rounded-lg border border-surface-border bg-surface p-4">
          <div className="text-xs font-mono text-gray-400">ALERT BUDGET RATE</div>
          <div className="mt-2 text-3xl font-bold font-mono text-cyan-400">{metrics.alert_budget_rate_pct.toFixed(2)}%</div>
          <div className="text-[11px] text-gray-500 mt-1">Target Budget: {metrics.target_alert_budget_pct.toFixed(1)}%</div>
        </div>

        <div className="rounded-lg border border-surface-border bg-surface p-4">
          <div className="text-xs font-mono text-gray-400">FALSE POSITIVE RATE</div>
          <div className="mt-2 text-3xl font-bold font-mono text-amber-400">{(metrics.model_performance.false_positive_rate * 100).toFixed(2)}%</div>
          <div className="text-[11px] text-gray-500 mt-1">Tuned for Analyst Alert Budget</div>
        </div>
      </div>

      {/* Detailed Metrics Cards */}
      <div className="grid grid-cols-2 gap-6">
        {/* Analyst Feedback Verdicts */}
        <div className="rounded-lg border border-surface-border bg-surface p-5 text-gray-200">
          <h3 className="text-sm font-mono font-semibold uppercase tracking-wider text-white mb-4 flex items-center space-x-2">
            <CheckCircle2 className="h-4 w-4 text-emerald-400" />
            <span>Analyst Feedback Loop Breakdown</span>
          </h3>

          <div className="space-y-4 font-mono text-xs">
            <div className="flex justify-between items-center bg-gray-900/60 p-3 rounded border border-gray-800">
              <span className="text-emerald-400 flex items-center space-x-2">
                <CheckCircle2 className="h-4 w-4" />
                <span>Confirmed True Positives (Accepted)</span>
              </span>
              <span className="text-white font-bold text-base">{metrics.feedback_counts.accepted_true_positives}</span>
            </div>

            <div className="flex justify-between items-center bg-gray-900/60 p-3 rounded border border-gray-800">
              <span className="text-red-400 flex items-center space-x-2">
                <XCircle className="h-4 w-4" />
                <span>Dismissed False Positives (Rejected)</span>
              </span>
              <span className="text-white font-bold text-base">{metrics.feedback_counts.rejected_false_positives}</span>
            </div>

            <div className="flex justify-between items-center bg-gray-900/60 p-3 rounded border border-gray-800">
              <span className="text-amber-400 flex items-center space-x-2">
                <ShieldCheck className="h-4 w-4" />
                <span>Open SOC Investigations</span>
              </span>
              <span className="text-white font-bold text-base">{metrics.feedback_counts.open_investigations}</span>
            </div>
          </div>
        </div>

        {/* Dual-Tier ML Architecture Overview */}
        <div className="rounded-lg border border-surface-border bg-surface p-5 text-gray-200">
          <h3 className="text-sm font-mono font-semibold uppercase tracking-wider text-white mb-4 flex items-center space-x-2">
            <Cpu className="h-4 w-4 text-cyan-400" />
            <span>Dual-Tier Engine Architecture</span>
          </h3>

          <div className="space-y-3 font-mono text-xs">
            <div className="bg-gray-900/60 p-3 rounded border border-gray-800 space-y-1">
              <div className="text-cyan-300 font-bold">Tier 0: Isolation Forest Baseline</div>
              <div className="text-gray-400 leading-relaxed">
                Non-parametric tree-based anomaly detector on sliding-window behavioral features. Min-max risk score calibration (0-100).
              </div>
            </div>

            <div className="bg-gray-900/60 p-3 rounded border border-gray-800 space-y-1">
              <div className="text-cyan-300 font-bold">Tier 1: PyTorch GRU Sequence Model</div>
              <div className="text-gray-400 leading-relaxed">
                Evaluates temporal command sequence transitions and entity-resource access graphs. Ensemble score blending (60% T0 + 40% T1).
              </div>
            </div>

            <div className="bg-gray-900/60 p-3 rounded border border-gray-800 space-y-1">
              <div className="text-cyan-300 font-bold">Explainability: SHAP + LLM Brief</div>
              <div className="text-gray-400 leading-relaxed">
                TreeExplainer local feature importance attribution + OpenAI GPT natural-language analyst brief with rule-based fallback.
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
