'use client';

import React from 'react';

interface RiskScoreBadgeProps {
  score: number;
}

export function RiskScoreBadge({ score }: RiskScoreBadgeProps) {
  let colorStyle = 'bg-emerald-950/80 border-emerald-500/50 text-emerald-400';
  let label = 'LOW';

  if (score >= 85) {
    colorStyle = 'bg-red-950/80 border-red-500/80 text-red-400 animate-pulse';
    label = 'CRITICAL';
  } else if (score >= 70) {
    colorStyle = 'bg-amber-950/80 border-amber-500/60 text-amber-400';
    label = 'HIGH';
  } else if (score >= 50) {
    colorStyle = 'bg-yellow-950/60 border-yellow-500/40 text-yellow-300';
    label = 'MEDIUM';
  }

  return (
    <div className={`flex items-center space-x-2 rounded-md border px-2.5 py-1 text-xs font-mono font-bold ${colorStyle}`}>
      <span>{score.toFixed(1)}</span>
      <span className="text-[10px] opacity-75 uppercase">({label})</span>
    </div>
  );
}
