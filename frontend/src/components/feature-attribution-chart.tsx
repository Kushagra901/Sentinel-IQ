'use client';

import React from 'react';
import { FactorAttribution } from '@/lib/types';
import { BarChart3 } from 'lucide-react';

interface FeatureAttributionChartProps {
  factors: FactorAttribution[];
}

const barColors = [
  'from-cyan-500 to-blue-500',
  'from-violet-500 to-purple-500',
  'from-emerald-500 to-teal-500',
  'from-amber-500 to-orange-500',
  'from-pink-500 to-rose-500',
  'from-blue-500 to-indigo-500',
];

export function FeatureAttributionChart({ factors }: FeatureAttributionChartProps) {
  if (!factors || factors.length === 0) return null;

  const maxAttribution = Math.max(...factors.map(f => f.attribution), 0.01);

  return (
    <div className="glass-card-static overflow-hidden">
      <div className="flex items-center gap-2.5 px-5 py-3.5 border-b border-white/[0.06]">
        <div className="rounded-lg bg-violet-500/10 p-1.5">
          <BarChart3 className="h-4 w-4 text-violet-400" />
        </div>
        <div>
          <h4 className="text-sm font-semibold text-white tracking-tight">SHAP Feature Attribution</h4>
          <p className="text-[10px] text-slate-500 mt-0.5">Baseline deviation importance scores</p>
        </div>
      </div>

      <div className="p-5 space-y-4">
        {factors.map((f, i) => {
          const pct = Math.round((f.attribution / maxAttribution) * 100);
          const displayPct = Math.round(f.attribution * 100);
          const colorClass = barColors[i % barColors.length];

          return (
            <div key={i} className="space-y-2">
              <div className="flex items-center justify-between">
                <span className="text-xs font-medium text-slate-300 font-mono">{f.feature}</span>
                <div className="flex items-center gap-3 text-xs font-mono">
                  <span className="text-slate-500">{String(f.value)}</span>
                  <span className="font-bold text-white bg-white/[0.06] rounded-md px-2 py-0.5 text-[11px]">
                    {displayPct}%
                  </span>
                </div>
              </div>

              <div className="h-2 w-full rounded-full bg-white/[0.04] overflow-hidden">
                <div
                  className={`h-full rounded-full bg-gradient-to-r ${colorClass} transition-all duration-700 ease-out`}
                  style={{ width: `${pct}%` }}
                />
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
