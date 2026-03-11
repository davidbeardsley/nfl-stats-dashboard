'use client';

import { useQuery } from '@tanstack/react-query';
import { fetchScoreboard } from '@/lib/espn';
import { SCOREBOARD_REFETCH } from '@/lib/constants';
import ScoreCard from '@/components/ScoreCard';
import LoadingSkeleton from '@/components/LoadingSkeleton';
import ErrorState from '@/components/ErrorState';

export default function ScoreboardPage() {
  const { data, isLoading, error, refetch } = useQuery({
    queryKey: ['scoreboard'],
    queryFn: () => fetchScoreboard(),
    refetchInterval: SCOREBOARD_REFETCH,
  });

  if (isLoading) return <LoadingSkeleton rows={6} />;
  if (error) return <ErrorState message="Failed to load scoreboard" retry={() => refetch()} />;

  const events = data?.events ?? [];

  return (
    <div>
      <h1 className="mb-4 text-2xl font-bold">Live Scoreboard</h1>
      {data?.season && (
        <p className="mb-4 text-sm text-gray-500 dark:text-gray-400">
          {data.season.type?.name} - Week {data.week?.number}
        </p>
      )}
      {events.length === 0 && (
        <p className="text-gray-500 dark:text-gray-400">No games scheduled.</p>
      )}
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
        {events.map((game: any) => (
          <ScoreCard key={game.id} game={game} />
        ))}
      </div>
    </div>
  );
}
