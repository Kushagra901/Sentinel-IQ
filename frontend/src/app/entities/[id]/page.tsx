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
    <div className="space-y-4">
      <Link
        href="/"
        className="inline-flex items-center space-x-1.5 text-xs font-mono text-gray-400 hover:text-white transition-colors"
      >
        <ArrowLeft className="h-3.5 w-3.5" />
        <span>Return to SOC Alert Queue</span>
      </Link>

      {loading ? (
        <div className="rounded-lg border border-surface-border bg-surface p-12 text-center text-gray-400 font-mono text-sm">
          Loading Entity UEBA Timeline for {entityId}...
        </div>
      ) : error ? (
        <div className="rounded-lg border border-red-900 bg-red-950/40 p-8 text-center text-red-400 font-mono text-sm">
          {error}
        </div>
      ) : data ? (
        <EntityTimeline data={data} />
      ) : null}
    </div>
  );
}
