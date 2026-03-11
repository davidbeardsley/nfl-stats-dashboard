'use client';

import { useQuery } from '@tanstack/react-query';
import { fetchScoreboard } from '@/lib/espn';
import PlayerLeaderCard from '@/components/PlayerLeaderCard';
import ChartBar from '@/components/ChartBar';
import LoadingSkeleton from '@/components/LoadingSkeleton';
import ErrorState from '@/components/ErrorState';

export default function LeadersPage() {
  const { data, isLoading, error, refetch } = useQuery({
    queryKey: ['scoreboard-leaders'],
    queryFn: () => fetchScoreboard(),
  });

  if (isLoading) return <LoadingSkeleton rows={8} />;
  if (error) return <ErrorState message="Failed to load player leaders" retry={() => refetch()} />;

  const leaders = data?.leagues?.[0]?.leaders ?? [];

  const passingLeaders = leaders.find((l: any) => l.name === 'passingYards' || l.shortDisplayName === 'PASS')?.leaders ?? [];
  const rushingLeaders = leaders.find((l: any) => l.name === 'rushingYards' || l.shortDisplayName === 'RUSH')?.leaders ?? [];
  const receivingLeaders = leaders.find((l: any) => l.name === 'receivingYards' || l.shortDisplayName === 'REC')?.leaders ?? [];

  return (
    <div>
      <h1 className="mb-6 text-2xl font-bold">Player Leaders</h1>

      <div className="grid gap-6 lg:grid-cols-3">
        <PlayerLeaderCard title="Passing Leaders" leaders={passingLeaders.slice(0, 10)} statLabel="Pass Yards" />
        <PlayerLeaderCard title="Rushing Leaders" leaders={rushingLeaders.slice(0, 10)} statLabel="Rush Yards" />
        <PlayerLeaderCard title="Receiving Leaders" leaders={receivingLeaders.slice(0, 10)} statLabel="Rec Yards" />
      </div>

      {passingLeaders.length > 0 && (
        <div className="mt-6 card">
          <h3 className="mb-2 font-semibold">Passing Yards Comparison</h3>
          <ChartBar
            data={passingLeaders.slice(0, 10).map((l: any) => ({
              name: l.athlete?.shortName || l.athlete?.displayName || 'Unknown',
              value: l.value || 0,
            }))}
            color="#6366f1"
          />
        </div>
      )}

      {rushingLeaders.length > 0 && (
        <div className="mt-6 card">
          <h3 className="mb-2 font-semibold">Rushing Yards Comparison</h3>
          <ChartBar
            data={rushingLeaders.slice(0, 10).map((l: any) => ({
              name: l.athlete?.shortName || l.athlete?.displayName || 'Unknown',
              value: l.value || 0,
            }))}
            color="#22c55e"
          />
        </div>
      )}
    </div>
  );
}
