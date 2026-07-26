'use client';

import React from 'react';
import { useParams } from 'next/navigation';
import { EntityTimeline } from '@/components/entity-timeline';
import { fetchEntityHistory } from '@/lib/api';
import { EntityHistory } from '@/lib/types';
import Link from 'next/link';
import { ArrowLeft } from 'lucide-react';

export default function EntityHistoryPage() {
  const params = useParams();
  const entityId = params.id as string;

  const [data, setData] = React.useState<EntityHistory | null>(null);
  const [loading, setLoading] = React.useState<boolean>(true);
  const [error, setError] = React.useState<string | null>(null);

  React.useEffect(() => {
    async function load() {
      try {
        const res = await fetchEntityHistory(entityId);
        setData(res);
      } catch (err: any) {
        setError(err.message || 'Failed to load entity history');
      } finally {
        setLoading(false);
      }
    }
    if (entityId) load();
  }, [entityId]);

  return (
    <div className="space-y-6">
      <Link
        href="/"
        className="inline-flex items-center gap-2 text-sm text-slate-400 hover:text-white transition-colors group"
      >
        <ArrowLeft className="h-4 w-4 group-hover:-translate-x-0.5 transition-transform" />
        <span>Back to Alert Queue</span>
      </Link>

      {loading ? (
        <div className="glass-card-static p-16 text-center">
          <div className="inline-flex items-center gap-3 text-slate-400">
            <div className="h-5 w-5 border-2 border-slate-600 border-t-blue-400 rounded-full animate-spin" />
            <span className="text-sm font-medium">Loading Entity Timeline for {entityId}...</span>
          </div>
        </div>
      ) : error ? (
        <div className="glass-card-static border-red-500/20 p-10 text-center">
          <p className="text-sm font-medium text-red-400">{error}</p>
        </div>
      ) : data ? (
        <EntityTimeline data={data} />
      ) : null}
    </div>
  );
}
