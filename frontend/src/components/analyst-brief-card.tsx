'use client';

import React from 'react';
import { Bot, Sparkles, CheckCircle2, XCircle } from 'lucide-react';
import { submitFeedback } from '@/lib/api';

interface AnalystBriefCardProps {
  alertId: string;
  briefText: string;
  status: string;
  onFeedbackSubmitted?: () => void;
}

export function AnalystBriefCard({ alertId, briefText, status, onFeedbackSubmitted }: AnalystBriefCardProps) {
  const [loading, setLoading] = React.useState(false);
  const [feedbackState, setFeedbackState] = React.useState(status);

  const handleAction = async (action: 'ACCEPT_TRUE_POSITIVE' | 'REJECT_FALSE_POSITIVE') => {
    setLoading(true);
    try {
      await submitFeedback(alertId, 'soc_analyst_1', action);
      setFeedbackState(action === 'ACCEPT_TRUE_POSITIVE' ? 'ACCEPTED' : 'REJECTED');
      if (onFeedbackSubmitted) onFeedbackSubmitted();
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="glass-card-static overflow-hidden">
      {/* Header */}
      <div className="flex items-center justify-between px-5 py-3.5 bg-gradient-to-r from-cyan-500/[0.06] to-violet-500/[0.04] border-b border-white/[0.06]">
        <div className="flex items-center gap-2.5">
          <div className="rounded-lg bg-cyan-500/10 p-1.5">
            <Sparkles className="h-4 w-4 text-cyan-400" />
          </div>
          <div>
            <h4 className="text-sm font-semibold text-white tracking-tight">AI Explainability Brief</h4>
            <p className="text-[10px] text-slate-500 mt-0.5">Powered by LLM + SHAP Attribution</p>
          </div>
        </div>
        <div className="flex items-center gap-1.5 text-[10px] font-mono text-slate-500">
          <Bot className="h-3.5 w-3.5" />
          SOC BRIEF v1.0
        </div>
      </div>

      {/* Brief content */}
      <div className="px-5 py-4">
        <div className="text-[13px] leading-relaxed text-slate-300 whitespace-pre-line">
          {briefText}
        </div>
      </div>

      {/* Actions footer */}
      <div className="flex items-center justify-between px-5 py-3.5 bg-white/[0.02] border-t border-white/[0.06]">
        <div className="flex items-center gap-2 text-xs text-slate-500">
          <span>Verdict:</span>
          <span className={`font-semibold ${
            feedbackState === 'ACCEPTED' ? 'text-emerald-400' :
            feedbackState === 'REJECTED' ? 'text-red-400' :
            'text-slate-300'
          }`}>
            {feedbackState}
          </span>
        </div>

        <div className="flex items-center gap-2.5">
          <button
            onClick={() => handleAction('ACCEPT_TRUE_POSITIVE')}
            disabled={loading || feedbackState === 'ACCEPTED'}
            className={`flex items-center gap-1.5 rounded-lg border px-3.5 py-2 text-xs font-semibold transition-all duration-200 ${
              feedbackState === 'ACCEPTED'
                ? 'border-emerald-500/30 bg-emerald-500/10 text-emerald-400'
                : 'border-emerald-500/20 bg-emerald-500/[0.06] text-emerald-400 hover:bg-emerald-500/[0.12] hover:border-emerald-500/30'
            }`}
          >
            <CheckCircle2 className="h-3.5 w-3.5" />
            <span>Confirm TP</span>
          </button>

          <button
            onClick={() => handleAction('REJECT_FALSE_POSITIVE')}
            disabled={loading || feedbackState === 'REJECTED'}
            className={`flex items-center gap-1.5 rounded-lg border px-3.5 py-2 text-xs font-semibold transition-all duration-200 ${
              feedbackState === 'REJECTED'
                ? 'border-red-500/30 bg-red-500/10 text-red-400'
                : 'border-red-500/20 bg-red-500/[0.06] text-red-400 hover:bg-red-500/[0.12] hover:border-red-500/30'
            }`}
          >
            <XCircle className="h-3.5 w-3.5" />
            <span>Dismiss FP</span>
          </button>
        </div>
      </div>
    </div>
  );
}
