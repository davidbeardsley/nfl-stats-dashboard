'use client';

import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { fetchScoreboard } from '@/lib/espn';
import WeekSelector from '@/components/WeekSelector';
import GameCard from '@/components/GameCard';
import LoadingSkeleton from '@/components/LoadingSkeleton';
import ErrorState from '@/components/ErrorState';

export default function SchedulePage() {
  const [week, setWeek] = useState(1);
  const [seasonType, setSeasonType] = useState(2);

  const { data, isLoading, error, refetch } = useQuery({
    queryKey: ['schedule', week, seasonType],
    queryFn: () => fetchScoreboard(week, seasonType),
  });

  function handleWeekSelect(w: number, st: number) {
    setWeek(w);
    setSeasonType(st);
  }

  return (
    <div>
      <h1 className="mb-4 text-2xl font-bold">Schedule</h1>
      <div className="mb-6">
        <WeekSelector selectedWeek={week} selectedSeasonType={seasonType} onSelect={handleWeekSelect} />
      </div>

      {isLoading && <LoadingSkeleton rows={6} />}
      {error && <ErrorState message="Failed to load schedule" retry={() => refetch()} />}

      {data && (
        <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
          {(data.events ?? []).map((game: any) => (
            <GameCard key={game.id} game={game} />
          ))}
          {(data.events ?? []).length === 0 && (
            <p className="col-span-full text-gray-500 dark:text-gray-400">No games for this week.</p>
          )}
        </div>
      )}
    </div>
  );
}
