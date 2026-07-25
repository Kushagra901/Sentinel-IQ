'use client';

import React from 'react';
import { Bot, FileText, CheckCircle2, XCircle } from 'lucide-react';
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
    <div className="rounded-lg border border-surface-border bg-surface p-4 text-gray-200">
      <div className="flex items-center justify-between border-b border-surface-border pb-3">
        <div className="flex items-center space-x-2">
          <Bot className="h-4 w-4 text-cyan-400" />
          <h4 className="text-sm font-semibold text-cyan-300">LLM Explainability Narrative</h4>
        </div>
        <div className="text-[11px] font-mono text-gray-400">SOC BRIEF GENERATOR v1.0</div>
      </div>

      <div className="my-3 space-y-2 text-xs leading-relaxed text-gray-300 whitespace-pre-line font-sans">
        {briefText}
      </div>

      <div className="mt-4 flex items-center justify-between border-t border-surface-border pt-3">
        <div className="text-xs text-gray-400 font-mono">
          STATUS: <span className="text-white font-bold">{feedbackState}</span>
        </div>

        <div className="flex items-center space-x-2">
          <button
            onClick={() => handleAction('ACCEPT_TRUE_POSITIVE')}
            disabled={loading || feedbackState === 'ACCEPTED'}
            className={`flex items-center space-x-1.5 rounded border px-3 py-1.5 text-xs font-medium transition-colors ${
              feedbackState === 'ACCEPTED'
                ? 'border-emerald-700 bg-emerald-950/80 text-emerald-300'
                : 'border-emerald-800 bg-emerald-950/40 text-emerald-400 hover:bg-emerald-900/60'
            }`}
          >
            <CheckCircle2 className="h-3.5 w-3.5" />
            <span>Confirm True Positive</span>
          </button>

          <button
            onClick={() => handleAction('REJECT_FALSE_POSITIVE')}
            disabled={loading || feedbackState === 'REJECTED'}
            className={`flex items-center space-x-1.5 rounded border px-3 py-1.5 text-xs font-medium transition-colors ${
              feedbackState === 'REJECTED'
                ? 'border-red-700 bg-red-950/80 text-red-300'
                : 'border-red-800 bg-red-950/40 text-red-400 hover:bg-red-900/60'
            }`}
          >
            <XCircle className="h-3.5 w-3.5" />
            <span>Dismiss False Positive</span>
          </button>
        </div>
      </div>
    </div>
  );
}
