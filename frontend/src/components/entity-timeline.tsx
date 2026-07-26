'use client';

import React from 'react';
import { EntityHistory } from '@/lib/types';
import { User, ShieldAlert, Clock, MapPin, Globe, Terminal, Activity } from 'lucide-react';

interface EntityTimelineProps {
  data: EntityHistory;
}

export function EntityTimeline({ data }: EntityTimelineProps) {
  const { entity, access_timeline, past_alerts } = data;

  return (
    <div className="space-y-6">
      {/* Entity Profile Header */}
      <div className="glass-card-static p-6">
        <div className="flex items-start justify-between pb-5 border-b border-white/[0.06]">
          <div className="flex items-center gap-4">
            <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-gradient-to-br from-blue-500/15 to-violet-500/10 border border-blue-500/25 text-blue-400">
              <User className="h-6 w-6" />
            </div>
            <div>
              <h2 className="text-xl font-bold text-white tracking-tight">{entity.entity_id}</h2>
              <div className="flex items-center gap-4 text-xs text-slate-500 mt-1">
                <span className="font-mono">TYPE: <span className="text-slate-300">{entity.entity_type}</span></span>
                <span className="font-mono">DEPT: <span className="text-slate-300">{entity.department || 'N/A'}</span></span>
              </div>
            </div>
          </div>

          <div className="flex items-center gap-3">
            <div className="rounded-xl bg-white/[0.03] border border-white/[0.06] px-4 py-2.5 text-right">
              <div className="text-[10px] font-medium tracking-wider text-slate-500 uppercase">Cold Start</div>
              <div className={`text-sm font-bold mt-0.5 ${entity.is_cold_start ? 'text-amber-400' : 'text-slate-400'}`}>
                {entity.is_cold_start ? 'BAYES PRIOR' : 'FALSE'}
              </div>
            </div>

            <div className="rounded-xl bg-white/[0.03] border border-white/[0.06] px-4 py-2.5 text-right">
              <div className="text-[10px] font-medium tracking-wider text-slate-500 uppercase">Risk Baseline</div>
              <div className="text-sm font-bold text-white mt-0.5 font-mono">{entity.risk_baseline.toFixed(1)} / 100</div>
            </div>
          </div>
        </div>

        {/* Past Alerts */}
        {past_alerts.length > 0 && (
          <div className="mt-5">
            <h4 className="text-[11px] font-medium tracking-wider text-slate-500 uppercase mb-3 flex items-center gap-2">
              <Activity className="h-3.5 w-3.5" />
              Historical Incidents ({past_alerts.length})
            </h4>
            <div className="flex flex-wrap gap-2">
              {past_alerts.map((a) => (
                <div key={a.alert_id} className="flex items-center gap-2 rounded-lg border border-red-500/15 bg-red-500/[0.06] px-3 py-1.5 text-xs font-medium text-red-300">
                  <ShieldAlert className="h-3.5 w-3.5" />
                  <span>{a.anomaly_type}</span>
                  <span className="text-red-500/60 font-mono text-[10px]">{a.risk_score.toFixed(1)}</span>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* Access Log Timeline */}
      <div className="glass-card-static overflow-hidden">
        <div className="flex items-center gap-2.5 px-6 py-4 border-b border-white/[0.06] bg-white/[0.02]">
          <div className="rounded-lg bg-cyan-500/10 p-1.5">
            <Clock className="h-4 w-4 text-cyan-400" />
          </div>
          <div>
            <h3 className="text-sm font-semibold text-white tracking-tight">Access Event Timeline</h3>
            <p className="text-[10px] text-slate-500 mt-0.5">{access_timeline.length} chronological events</p>
          </div>
        </div>

        <div className="p-5 space-y-3">
          {access_timeline.map((log, idx) => {
            const isFailed = log.status === 'FAILURE';
            return (
              <div
                key={log.log_id}
                className={`rounded-xl border p-4 transition-all duration-200 animate-fade-in-up ${
                  isFailed
                    ? 'border-red-500/15 bg-red-500/[0.04] hover:bg-red-500/[0.06]'
                    : 'border-white/[0.05] bg-white/[0.02] hover:bg-white/[0.04]'
                }`}
                style={{ animationDelay: `${idx * 30}ms` }}
              >
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-3">
                    <span className="text-xs text-slate-500 font-mono">
                      {new Date(log.timestamp).toLocaleString([], { month: 'short', day: '2-digit', hour: '2-digit', minute: '2-digit' })}
                    </span>
                    <span className={`inline-flex items-center rounded-md border px-2 py-0.5 text-[10px] font-bold uppercase ${
                      isFailed
                        ? 'bg-red-500/10 text-red-400 border-red-500/20'
                        : 'bg-emerald-500/10 text-emerald-400 border-emerald-500/20'
                    }`}>
                      {log.status}
                    </span>
                    <span className="text-sm font-medium text-white">{log.resource_accessed}</span>
                  </div>

                  <div className="flex items-center gap-4 text-xs text-slate-500 font-mono">
                    <div className="flex items-center gap-1.5">
                      <Globe className="h-3 w-3 text-slate-600" />
                      {log.source_ip}
                    </div>
                    <div className="flex items-center gap-1.5">
                      <MapPin className="h-3 w-3 text-slate-600" />
                      {log.geo_location}
                    </div>
                  </div>
                </div>

                {log.command_sequence && log.command_sequence.length > 0 && (
                  <div className="mt-3 rounded-lg bg-black/40 border border-white/[0.04] p-3 font-mono text-[11px] text-emerald-400/80 flex items-start gap-2">
                    <Terminal className="h-3.5 w-3.5 mt-0.5 text-slate-600 flex-shrink-0" />
                    <div className="space-y-0.5">
                      {log.command_sequence.map((cmd, idx) => (
                        <div key={idx}>$ {cmd}</div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}
