'use client';

import { useParams } from 'next/navigation';
import { useQuery } from '@tanstack/react-query';
import { fetchTeamDetail, fetchTeamRoster, fetchTeamSchedule } from '@/lib/espn';
import TeamHeader from '@/components/TeamHeader';
import RosterTable from '@/components/RosterTable';
import ChartLine from '@/components/ChartLine';
import ChartRadar from '@/components/ChartRadar';
import LoadingSkeleton from '@/components/LoadingSkeleton';
import ErrorState from '@/components/ErrorState';
import { cn } from '@/lib/utils';

export default function TeamDetailPage() {
  const params = useParams();
  const teamId = params.id as string;

  const teamQuery = useQuery({
    queryKey: ['team', teamId],
    queryFn: () => fetchTeamDetail(teamId),
  });

  const rosterQuery = useQuery({
    queryKey: ['roster', teamId],
    queryFn: () => fetchTeamRoster(teamId),
  });

  const scheduleQuery = useQuery({
    queryKey: ['team-schedule', teamId],
    queryFn: () => fetchTeamSchedule(teamId),
  });

  if (teamQuery.isLoading) return <LoadingSkeleton rows={8} />;
  if (teamQuery.error) return <ErrorState message="Failed to load team" retry={() => teamQuery.refetch()} />;

  const team = teamQuery.data?.team;
  if (!team) return <ErrorState message="Team not found" />;

  const rosterGroups = rosterQuery.data?.athletes ?? [];
  const schedule = scheduleQuery.data?.events ?? [];
  const last5 = schedule
    .filter((e: any) => e.competitions?.[0]?.status?.type?.completed)
    .slice(-5);

  // Build score progression for line chart from last 5 games
  const scoreData = last5.map((game: any, idx: number) => {
    const comp = game.competitions[0];
    const us = comp.competitors?.find((c: any) => c.id === teamId || c.team?.id === teamId);
    const them = comp.competitors?.find((c: any) => c.id !== teamId && c.team?.id !== teamId);
    return {
      name: `G${idx + 1}`,
      team: Number(us?.score ?? 0),
      opponent: Number(them?.score ?? 0),
    };
  });

  // Build radar chart data from team record stats if available
  const record = team.record?.items?.[0];
  const radarData = record?.stats
    ? [
        { subject: 'Wins', value: record.stats.find((s: any) => s.name === 'wins')?.value ?? 0, fullMark: 17 },
        { subject: 'PF', value: Math.min((record.stats.find((s: any) => s.name === 'pointsFor')?.value ?? 0) / 30, 17), fullMark: 17 },
        { subject: 'PA Inv', value: Math.max(17 - (record.stats.find((s: any) => s.name === 'pointsAgainst')?.value ?? 0) / 30, 0), fullMark: 17 },
        { subject: 'Streak', value: Math.abs(record.stats.find((s: any) => s.name === 'streak')?.value ?? 0), fullMark: 10 },
      ]
    : [];

  return (
    <div className="space-y-6">
      <TeamHeader team={team} />

      {(scoreData.length > 0 || radarData.length > 0) && (
        <div className="grid gap-6 lg:grid-cols-2">
          {scoreData.length > 0 && (
            <div className="card">
              <h3 className="mb-2 font-semibold">Last {scoreData.length} Games - Score Trend</h3>
              <ChartLine
                data={scoreData}
                lines={[
                  { dataKey: 'team', color: `#${team.color || '3b82f6'}`, name: team.abbreviation },
                  { dataKey: 'opponent', color: '#94a3b8', name: 'Opponent' },
                ]}
                height={250}
              />
            </div>
          )}
          {radarData.length > 0 && (
            <div className="card">
              <h3 className="mb-2 font-semibold">Team Profile</h3>
              <ChartRadar data={radarData} color={`#${team.color || '3b82f6'}`} height={250} />
            </div>
          )}
        </div>
      )}

      {/* Last 5 results */}
      {last5.length > 0 && (
        <div className="card">
          <h3 className="mb-3 font-semibold">Last 5 Results</h3>
          <div className="space-y-2">
            {last5.map((game: any) => {
              const comp = game.competitions[0];
              const us = comp.competitors?.find((c: any) => c.id === teamId || c.team?.id === teamId);
              const them = comp.competitors?.find((c: any) => c.id !== teamId && c.team?.id !== teamId);
              const won = us?.winner;
              return (
                <div key={game.id} className="flex items-center justify-between rounded-lg p-2 hover:bg-gray-50 dark:hover:bg-gray-800/50">
                  <div className="flex items-center gap-2">
                    <span className={cn('w-6 text-center text-xs font-bold', won ? 'text-green-600' : 'text-red-500')}>
                      {won ? 'W' : 'L'}
                    </span>
                    <span className="text-sm">vs {them?.team?.displayName || 'TBD'}</span>
                  </div>
                  <span className="text-sm font-medium tabular-nums">
                    {us?.score} - {them?.score}
                  </span>
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* Schedule */}
      {scheduleQuery.isLoading && <LoadingSkeleton rows={5} />}
      {schedule.length > 0 && (
        <div className="card">
          <h3 className="mb-3 font-semibold">Full Schedule</h3>
          <div className="space-y-2">
            {schedule.map((game: any) => {
              const comp = game.competitions?.[0];
              if (!comp) return null;
              const us = comp.competitors?.find((c: any) => c.id === teamId || c.team?.id === teamId);
              const them = comp.competitors?.find((c: any) => c.id !== teamId && c.team?.id !== teamId);
              const completed = comp.status?.type?.completed;
              return (
                <div key={game.id} className="flex items-center justify-between rounded-lg p-2 text-sm hover:bg-gray-50 dark:hover:bg-gray-800/50">
                  <div className="flex items-center gap-2">
                    {completed && (
                      <span className={cn('w-6 text-center text-xs font-bold', us?.winner ? 'text-green-600' : 'text-red-500')}>
                        {us?.winner ? 'W' : 'L'}
                      </span>
                    )}
                    <span>{us?.homeAway === 'home' ? 'vs' : '@'} {them?.team?.shortDisplayName || them?.team?.displayName || 'TBD'}</span>
                  </div>
                  <span className="tabular-nums text-gray-500">
                    {completed ? `${us?.score}-${them?.score}` : comp.status?.type?.shortDetail || new Date(game.date).toLocaleDateString()}
                  </span>
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* Roster */}
      {rosterQuery.isLoading && <LoadingSkeleton rows={10} />}
      {rosterGroups.map((group: any) => (
        <RosterTable key={group.position} athletes={group.items ?? []} title={group.position || 'Players'} />
      ))}
    </div>
  );
}
