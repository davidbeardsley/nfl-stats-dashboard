'use client';

import { useQuery } from '@tanstack/react-query';
import { fetchStandings } from '@/lib/espn';
import StandingsTable from '@/components/StandingsTable';
import LoadingSkeleton from '@/components/LoadingSkeleton';
import ErrorState from '@/components/ErrorState';

export default function StandingsPage() {
  const { data, isLoading, error, refetch } = useQuery({
    queryKey: ['standings'],
    queryFn: () => fetchStandings(),
  });

  if (isLoading) return <LoadingSkeleton rows={8} />;
  if (error) return <ErrorState message="Failed to load standings" retry={() => refetch()} />;

  const children = data?.children ?? [];

  return (
    <div>
      <h1 className="mb-6 text-2xl font-bold">Standings</h1>
      {children.map((conference: any) => (
        <div key={conference.name} className="mb-8">
          <h2 className="mb-4 text-xl font-semibold">{conference.name}</h2>
          <div className="space-y-4">
            {(conference.children ?? []).map((division: any) => (
              <StandingsTable
                key={division.name}
                title={division.name}
                entries={division.standings?.entries ?? []}
              />
            ))}
          </div>
        </div>
      ))}
    </div>
  );
}
