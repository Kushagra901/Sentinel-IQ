'use client';

import React from 'react';

interface RiskScoreBadgeProps {
  score: number;
  size?: 'sm' | 'md';
}

export function RiskScoreBadge({ score, size = 'sm' }: RiskScoreBadgeProps) {
  let bg = 'bg-emerald-500/10 border-emerald-500/25 text-emerald-400';
  let label = 'LOW';
  let dot = 'bg-emerald-400';

  if (score >= 85) {
    bg = 'bg-red-500/10 border-red-500/30 text-red-400';
    label = 'CRITICAL';
    dot = 'bg-red-400';
  } else if (score >= 70) {
    bg = 'bg-amber-500/10 border-amber-500/25 text-amber-400';
    label = 'HIGH';
    dot = 'bg-amber-400';
  } else if (score >= 50) {
    bg = 'bg-yellow-500/10 border-yellow-500/20 text-yellow-400';
    label = 'MEDIUM';
    dot = 'bg-yellow-400';
  }

  const sizeClasses = size === 'md'
    ? 'px-3.5 py-1.5 text-sm gap-2.5'
    : 'px-2.5 py-1 text-xs gap-2';

  return (
    <div className={`inline-flex items-center rounded-lg border font-mono font-semibold ${bg} ${sizeClasses}`}>
      <span className={`h-1.5 w-1.5 rounded-full ${dot} ${score >= 85 ? 'animate-pulse' : ''}`} />
      <span>{score.toFixed(1)}</span>
      <span className="text-[10px] font-medium opacity-60 uppercase">{label}</span>
    </div>
  );
}
