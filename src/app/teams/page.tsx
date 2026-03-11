'use client';

import { useQuery } from '@tanstack/react-query';
import { fetchTeams, fetchStandings } from '@/lib/espn';
import TeamStatsTable from '@/components/TeamStatsTable';
import ChartHorizontalBar from '@/components/ChartHorizontalBar';
import LoadingSkeleton from '@/components/LoadingSkeleton';
import ErrorState from '@/components/ErrorState';
import { getStatValue } from '@/lib/utils';

function buildTeamStats(teamsData: any, standingsData: any) {
  const standingsMap = new Map<string, any>();
  for (const conf of standingsData?.children ?? []) {
    for (const div of conf.children ?? []) {
      for (const entry of div.standings?.entries ?? []) {
        standingsMap.set(entry.team.id, entry);
      }
    }
  }

  const teams = (teamsData?.sports?.[0]?.leagues?.[0]?.teams ?? []).map((t: any) => {
    const team = t.team;
    const standing = standingsMap.get(team.id);
    const stats = standing?.stats ?? [];
    return {
      id: team.id,
      abbreviation: team.abbreviation,
      displayName: team.displayName,
      logo: team.logos?.[0]?.href,
      pointsFor: getStatValue(stats, 'pointsFor'),
      pointsAgainst: getStatValue(stats, 'pointsAgainst'),
      pointDifferential: getStatValue(stats, 'pointDifferential'),
      wins: getStatValue(stats, 'wins'),
      losses: getStatValue(stats, 'losses'),
    };
  });

  return teams;
}

export default function TeamsPage() {
  const teamsQuery = useQuery({ queryKey: ['teams'], queryFn: fetchTeams });
  const standingsQuery = useQuery({ queryKey: ['standings'], queryFn: () => fetchStandings() });

  const isLoading = teamsQuery.isLoading || standingsQuery.isLoading;
  const error = teamsQuery.error || standingsQuery.error;

  if (isLoading) return <LoadingSkeleton rows={10} />;
  if (error) return <ErrorState message="Failed to load team stats" retry={() => { teamsQuery.refetch(); standingsQuery.refetch(); }} />;

  const teams = buildTeamStats(teamsQuery.data, standingsQuery.data);

  const topOffense = [...teams].sort((a, b) => b.pointsFor - a.pointsFor).slice(0, 10);
  const topDefense = [...teams].sort((a, b) => a.pointsAgainst - b.pointsAgainst).slice(0, 10);

  return (
    <div>
      <h1 className="mb-6 text-2xl font-bold">Team Stats</h1>

      <div className="mb-6 grid gap-6 lg:grid-cols-2">
        <div className="card">
          <h3 className="mb-2 font-semibold">Top Offenses (Points For)</h3>
          <ChartHorizontalBar
            data={topOffense.map((t) => ({ name: t.abbreviation, value: t.pointsFor }))}
            color="#22c55e"
            height={300}
          />
        </div>
        <div className="card">
          <h3 className="mb-2 font-semibold">Top Defenses (Points Against - lower is better)</h3>
          <ChartHorizontalBar
            data={topDefense.map((t) => ({ name: t.abbreviation, value: t.pointsAgainst }))}
            color="#ef4444"
            height={300}
          />
        </div>
      </div>

      <TeamStatsTable
        title="All Teams"
        teams={teams}
        statColumns={[
          { key: 'wins', label: 'W' },
          { key: 'losses', label: 'L' },
          { key: 'pointsFor', label: 'PF' },
          { key: 'pointsAgainst', label: 'PA' },
          { key: 'pointDifferential', label: '+/-' },
        ]}
      />
    </div>
  );
}
