'use client';

import React from 'react';
import { fetchMetricsSummary } from '@/lib/api';
import { MetricsSummary } from '@/lib/types';
import { BarChart3, CheckCircle2, XCircle, Cpu, TrendingUp, Grid3X3, Target, ShieldCheck } from 'lucide-react';
import {
  ResponsiveContainer,
  AreaChart,
  Area,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend
} from 'recharts';

export default function AnalyticsPage() {
  const [metrics, setMetrics] = React.useState<MetricsSummary | null>(null);

  React.useEffect(() => {
    fetchMetricsSummary().then(setMetrics).catch(console.error);
  }, []);

  if (!metrics) {
    return (
      <div className="glass-card-static p-16 text-center">
        <div className="inline-flex items-center gap-3 text-slate-400">
          <div className="h-5 w-5 border-2 border-slate-600 border-t-blue-400 rounded-full animate-spin" />
          <span className="text-sm font-medium">Loading Model Evaluation Metrics...</span>
        </div>
      </div>
    );
  }

  const prCurveData = metrics.pr_curve || [];
  const confusionMatrixData = metrics.confusion_matrix || [];

  const metricCards = [
    {
      label: 'PR-AUC Score',
      value: metrics.model_performance.pr_auc.toFixed(3),
      sub: 'Ground Truth Precision-Recall Area',
      color: 'gradient-text-emerald',
      accent: 'stat-card--emerald',
    },
    {
      label: 'Precision @ 1% Budget',
      value: `${metrics.model_performance.precision_at_1pct_budget.toFixed(1)}%`,
      sub: 'True Intrusion Rate in Top 1% Alerts',
      color: 'gradient-text-blue',
      accent: 'stat-card--blue',
    },
    {
      label: 'Alert Budget Rate',
      value: `${metrics.alert_budget_rate_pct.toFixed(2)}%`,
      sub: `Target Budget: ${metrics.target_alert_budget_pct.toFixed(1)}%`,
      color: 'text-cyan-400',
      accent: 'stat-card--cyan',
    },
    {
      label: 'False Positive Rate',
      value: `${(metrics.model_performance.false_positive_rate * 100).toFixed(2)}%`,
      sub: 'Tuned for Analyst Alert Budget',
      color: 'text-amber-400',
      accent: 'stat-card--amber',
    },
  ];

  const customTooltipStyle = {
    backgroundColor: 'rgba(6, 10, 19, 0.95)',
    borderColor: 'rgba(51, 65, 85, 0.3)',
    borderRadius: '10px',
    fontSize: '12px',
    boxShadow: '0 8px 32px rgba(0, 0, 0, 0.4)',
    backdropFilter: 'blur(12px)',
  };

  return (
    <div className="space-y-8">
      {/* Page Header */}
      <div className="flex items-center gap-4">
        <div className="rounded-xl bg-gradient-to-br from-blue-500/15 to-violet-500/10 border border-blue-500/25 p-3">
          <BarChart3 className="h-6 w-6 text-blue-400" />
        </div>
        <div>
          <h1 className="text-xl font-bold text-white tracking-tight">Model Performance & Analytics</h1>
          <p className="text-sm text-slate-500 mt-0.5">UEBA anomaly detector evaluation, PR-AUC metrics, and confusion matrix</p>
        </div>
      </div>

      {/* Key Metrics Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {metricCards.map((m, i) => (
          <div
            key={i}
            className={`glass-card-static stat-card ${m.accent} p-5 animate-fade-in-up`}
            style={{ animationDelay: `${i * 80}ms` }}
          >
            <div className="text-[11px] font-medium tracking-wider text-slate-400 uppercase">{m.label}</div>
            <div className={`mt-3 text-3xl font-bold font-mono tracking-tight ${m.color}`}>{m.value}</div>
            <div className="mt-2 text-[11px] text-slate-500">{m.sub}</div>
          </div>
        ))}
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        {/* PR Curve */}
        <div className="glass-card-static overflow-hidden">
          <div className="flex items-center gap-2.5 px-5 py-4 border-b border-white/[0.06] bg-white/[0.02]">
            <div className="rounded-lg bg-emerald-500/10 p-1.5">
              <TrendingUp className="h-4 w-4 text-emerald-400" />
            </div>
            <h3 className="text-sm font-semibold text-white tracking-tight">Precision-Recall Curve</h3>
          </div>
          <div className="p-5">
            {prCurveData.length > 0 ? (
              <div className="h-72 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <AreaChart data={prCurveData} margin={{ top: 10, right: 20, left: -10, bottom: 5 }}>
                    <defs>
                      <linearGradient id="colorPR" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="0%" stopColor="#10b981" stopOpacity={0.35} />
                        <stop offset="100%" stopColor="#10b981" stopOpacity={0.0} />
                      </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" stroke="rgba(51,65,85,0.3)" />
                    <XAxis
                      dataKey="recall"
                      stroke="#475569"
                      tick={{ fill: '#64748b', fontSize: 11 }}
                      label={{ value: 'Recall (%)', position: 'insideBottom', offset: -3, fill: '#64748b', fontSize: 11 }}
                    />
                    <YAxis
                      stroke="#475569"
                      tick={{ fill: '#64748b', fontSize: 11 }}
                      label={{ value: 'Precision (%)', angle: -90, position: 'insideLeft', fill: '#64748b', fontSize: 11 }}
                    />
                    <Tooltip contentStyle={customTooltipStyle} />
                    <Area type="monotone" dataKey="precision" name="Precision" stroke="#10b981" fillOpacity={1} fill="url(#colorPR)" strokeWidth={2.5} dot={false} activeDot={{ r: 4, fill: '#10b981', stroke: '#060a13', strokeWidth: 2 }} />
                  </AreaChart>
                </ResponsiveContainer>
              </div>
            ) : (
              <div className="h-72 flex items-center justify-center text-sm text-slate-500">
                Insufficient evaluation data
              </div>
            )}
          </div>
        </div>

        {/* Confusion Matrix */}
        <div className="glass-card-static overflow-hidden">
          <div className="flex items-center gap-2.5 px-5 py-4 border-b border-white/[0.06] bg-white/[0.02]">
            <div className="rounded-lg bg-cyan-500/10 p-1.5">
              <Grid3X3 className="h-4 w-4 text-cyan-400" />
            </div>
            <h3 className="text-sm font-semibold text-white tracking-tight">Anomaly-Type Confusion Matrix</h3>
          </div>
          <div className="p-5">
            {confusionMatrixData.length > 0 ? (
              <div className="h-72 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={confusionMatrixData} margin={{ top: 10, right: 20, left: -10, bottom: 30 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="rgba(51,65,85,0.3)" />
                    <XAxis dataKey="category" stroke="#475569" interval={0} tick={{ fontSize: 10, fill: '#64748b' }} angle={-20} textAnchor="end" />
                    <YAxis stroke="#475569" tick={{ fontSize: 11, fill: '#64748b' }} />
                    <Tooltip contentStyle={customTooltipStyle} />
                    <Legend wrapperStyle={{ fontSize: '11px', paddingTop: '10px' }} />
                    <Bar dataKey="true_positives" name="True Positives" fill="#10b981" radius={[6, 6, 0, 0]} />
                    <Bar dataKey="false_positives" name="False Positives" fill="#ef4444" radius={[6, 6, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            ) : (
              <div className="h-72 flex items-center justify-center text-sm text-slate-500">
                No anomaly categories logged yet
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Bottom Section */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        {/* Feedback Loop */}
        <div className="glass-card-static overflow-hidden">
          <div className="flex items-center gap-2.5 px-5 py-4 border-b border-white/[0.06] bg-white/[0.02]">
            <div className="rounded-lg bg-emerald-500/10 p-1.5">
              <Target className="h-4 w-4 text-emerald-400" />
            </div>
            <h3 className="text-sm font-semibold text-white tracking-tight">Analyst Feedback Loop</h3>
          </div>

          <div className="p-5 space-y-3">
            {[
              {
                icon: CheckCircle2,
                label: 'Confirmed True Positives',
                value: metrics.feedback_counts.accepted_true_positives,
                color: 'text-emerald-400',
                bg: 'bg-emerald-500/[0.06] border-emerald-500/15',
              },
              {
                icon: XCircle,
                label: 'Dismissed False Positives',
                value: metrics.feedback_counts.rejected_false_positives,
                color: 'text-red-400',
                bg: 'bg-red-500/[0.06] border-red-500/15',
              },
              {
                icon: ShieldCheck,
                label: 'Open SOC Investigations',
                value: metrics.feedback_counts.open_investigations,
                color: 'text-amber-400',
                bg: 'bg-amber-500/[0.06] border-amber-500/15',
              },
            ].map((item, i) => {
              const Icon = item.icon;
              return (
                <div key={i} className={`flex items-center justify-between rounded-xl border p-4 ${item.bg}`}>
                  <div className={`flex items-center gap-3 ${item.color}`}>
                    <Icon className="h-4 w-4" />
                    <span className="text-sm font-medium">{item.label}</span>
                  </div>
                  <span className="text-lg font-bold text-white font-mono">{item.value}</span>
                </div>
              );
            })}
          </div>
        </div>

        {/* ML Architecture */}
        <div className="glass-card-static overflow-hidden">
          <div className="flex items-center gap-2.5 px-5 py-4 border-b border-white/[0.06] bg-white/[0.02]">
            <div className="rounded-lg bg-violet-500/10 p-1.5">
              <Cpu className="h-4 w-4 text-violet-400" />
            </div>
            <h3 className="text-sm font-semibold text-white tracking-tight">Dual-Tier Engine Architecture</h3>
          </div>

          <div className="p-5 space-y-3">
            {[
              {
                title: 'Tier 0: Isolation Forest',
                desc: 'Non-parametric tree-based anomaly detector on sliding-window behavioral features. Min-max risk score calibration (0–100).',
                color: 'border-l-blue-500',
              },
              {
                title: 'Tier 1: PyTorch GRU Network',
                desc: 'Temporal command sequence transitions and entity-resource access graphs. Ensemble blending (60% T0 + 40% T1).',
                color: 'border-l-violet-500',
              },
              {
                title: 'Explainability: SHAP + LLM',
                desc: 'TreeExplainer local attribution + GPT natural-language analyst brief with deterministic rule-based fallback.',
                color: 'border-l-emerald-500',
              },
            ].map((tier, i) => (
              <div
                key={i}
                className="rounded-xl border border-white/[0.05] bg-white/[0.02] p-4 border-l-[3px] hover:bg-white/[0.04] transition-colors"
                style={{ borderLeftColor: tier.color.includes('blue') ? '#3b82f6' : tier.color.includes('violet') ? '#8b5cf6' : '#10b981' }}
              >
                <div className="text-sm font-semibold text-white mb-1">{tier.title}</div>
                <div className="text-xs text-slate-400 leading-relaxed">{tier.desc}</div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
