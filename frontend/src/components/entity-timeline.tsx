'use client';

import React from 'react';
import { EntityHistory } from '@/lib/types';
import { User, ShieldAlert, Clock, MapPin, Globe, Terminal } from 'lucide-react';

interface EntityTimelineProps {
  data: EntityHistory;
}

export function EntityTimeline({ data }: EntityTimelineProps) {
  const { entity, access_timeline, past_alerts } = data;

  return (
    <div className="space-y-6">
      {/* Entity Profile Header */}
      <div className="rounded-lg border border-surface-border bg-surface p-5 text-gray-200">
        <div className="flex items-center justify-between border-b border-surface-border pb-4">
          <div className="flex items-center space-x-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-blue-950/80 border border-blue-600/40 text-blue-400">
              <User className="h-6 w-6" />
            </div>
            <div>
              <h2 className="text-lg font-bold text-white font-mono">{entity.entity_id}</h2>
              <div className="flex items-center space-x-3 text-xs text-gray-400 font-mono mt-0.5">
                <span>TYPE: {entity.entity_type}</span>
                <span>DEPT: {entity.department || 'N/A'}</span>
              </div>
            </div>
          </div>

          <div className="flex items-center space-x-3 text-xs font-mono">
            <div className="rounded bg-gray-900 border border-gray-800 px-3 py-1.5 text-right">
              <div className="text-gray-400 text-[10px]">COLD START PRIOR</div>
              <div className="text-amber-400 font-bold">{entity.is_cold_start ? 'ENABLED (BAYES PRIOR)' : 'FALSE'}</div>
            </div>

            <div className="rounded bg-gray-900 border border-gray-800 px-3 py-1.5 text-right">
              <div className="text-gray-400 text-[10px]">RISK BASELINE</div>
              <div className="text-white font-bold">{entity.risk_baseline.toFixed(1)} / 100</div>
            </div>
          </div>
        </div>

        {/* Past Alerts Summary */}
        {past_alerts.length > 0 && (
          <div className="mt-4">
            <h4 className="text-xs font-mono text-gray-400 uppercase tracking-wider mb-2">Historical Alert Incidents ({past_alerts.length})</h4>
            <div className="flex flex-wrap gap-2">
              {past_alerts.map((a) => (
                <div key={a.alert_id} className="flex items-center space-x-2 rounded border border-red-800/40 bg-red-950/30 px-2.5 py-1 text-xs font-mono text-red-300">
                  <ShieldAlert className="h-3.5 w-3.5" />
                  <span>{a.anomaly_type} ({a.risk_score.toFixed(1)})</span>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* Chronological Access Log Timeline */}
      <div className="rounded-lg border border-surface-border bg-surface p-5">
        <h3 className="text-sm font-mono font-semibold uppercase tracking-wider text-white mb-4 flex items-center space-x-2">
          <Clock className="h-4 w-4 text-cyan-400" />
          <span>Chronological Access Event Timeline ({access_timeline.length} Events)</span>
        </h3>

        <div className="space-y-3">
          {access_timeline.map((log) => {
            const isFailed = log.status === 'FAILURE';
            return (
              <div
                key={log.log_id}
                className={`rounded-md border p-3 text-xs font-mono transition-colors ${
                  isFailed
                    ? 'border-red-900/60 bg-red-950/20'
                    : 'border-surface-border bg-gray-900/40'
                }`}
              >
                <div className="flex items-center justify-between text-gray-300">
                  <div className="flex items-center space-x-3">
                    <span className="text-gray-400">{new Date(log.timestamp).toLocaleString()}</span>
                    <span className={`px-1.5 py-0.5 rounded text-[10px] uppercase font-bold ${
                      isFailed ? 'bg-red-950 text-red-400 border border-red-800' : 'bg-emerald-950 text-emerald-400 border border-emerald-800'
                    }`}>
                      {log.status}
                    </span>
                    <span className="text-white font-semibold">{log.resource_accessed}</span>
                  </div>

                  <div className="flex items-center space-x-4 text-gray-400">
                    <div className="flex items-center space-x-1">
                      <Globe className="h-3 w-3 text-gray-500" />
                      <span>{log.source_ip}</span>
                    </div>
                    <div className="flex items-center space-x-1">
                      <MapPin className="h-3 w-3 text-gray-500" />
                      <span>{log.geo_location}</span>
                    </div>
                  </div>
                </div>

                {log.command_sequence && log.command_sequence.length > 0 && (
                  <div className="mt-2 rounded bg-black/60 p-2 text-[11px] text-emerald-400 border border-gray-800 flex items-start space-x-2">
                    <Terminal className="h-3.5 w-3.5 mt-0.5 text-gray-500 flex-shrink-0" />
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
