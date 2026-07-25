'use client';

import React from 'react';
import { FactorAttribution } from '@/lib/types';

interface FeatureAttributionChartProps {
  factors: FactorAttribution[];
}

export function FeatureAttributionChart({ factors }: FeatureAttributionChartProps) {
  if (!factors || factors.length === 0) return null;

  return (
    <div className="rounded-lg border border-surface-border bg-surface p-4 text-gray-200">
      <h4 className="text-xs font-mono font-semibold uppercase tracking-wider text-gray-400 mb-3">
        SHAP Feature Importance & Baseline Deviation
      </h4>

      <div className="space-y-2.5">
        {factors.map((f, i) => {
          const pct = Math.round(f.attribution * 100);
          return (
            <div key={i} className="space-y-1">
              <div className="flex justify-between text-xs font-mono">
                <span className="text-gray-300 font-medium">{f.feature}</span>
                <div className="flex items-center space-x-2">
                  <span className="text-gray-400">val: {String(f.value)}</span>
                  <span className="text-cyan-400 font-bold">{pct}%</span>
                </div>
              </div>

              <div className="h-1.5 w-full rounded-full bg-gray-800 overflow-hidden">
                <div
                  className="h-full rounded-full bg-cyan-500 transition-all duration-500"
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
