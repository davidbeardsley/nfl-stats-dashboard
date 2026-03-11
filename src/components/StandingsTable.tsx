'use client';

import Link from 'next/link';
import { getStatDisplay } from '@/lib/utils';

interface StandingsTableProps {
  title: string;
  entries: any[];
}

export default function StandingsTable({ title, entries }: StandingsTableProps) {
  const columns = [
    { key: 'wins', label: 'W' },
    { key: 'losses', label: 'L' },
    { key: 'ties', label: 'T' },
    { key: 'winPercent', label: 'PCT' },
    { key: 'pointsFor', label: 'PF' },
    { key: 'pointsAgainst', label: 'PA' },
    { key: 'streak', label: 'STRK' },
    { key: 'divisionWinPercent', label: 'DIV' },
    { key: 'leagueWinPercent', label: 'CONF' },
  ];

  return (
    <div className="card overflow-x-auto">
      <h3 className="mb-3 text-sm font-semibold text-gray-500 dark:text-gray-400">{title}</h3>
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b border-gray-200 dark:border-gray-700">
            <th className="pb-2 pr-4 text-left font-medium">Team</th>
            {columns.map((col) => (
              <th key={col.key} className="pb-2 px-2 text-center font-medium whitespace-nowrap">
                {col.label}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {entries.map((entry: any) => {
            const team = entry.team;
            return (
              <tr key={team.id} className="border-b border-gray-100 hover:bg-gray-50 dark:border-gray-800 dark:hover:bg-gray-800/50">
                <td className="py-2 pr-4">
                  <Link href={`/teams/${team.id}`} className="flex items-center gap-2 hover:text-blue-600">
                    {team.logos?.[0]?.href && (
                      <img src={team.logos[0].href} alt={team.abbreviation} className="h-5 w-5" />
                    )}
                    <span className="hidden font-medium sm:inline">{team.displayName}</span>
                    <span className="font-medium sm:hidden">{team.abbreviation}</span>
                  </Link>
                </td>
                {columns.map((col) => (
                  <td key={col.key} className="px-2 py-2 text-center tabular-nums">
                    {getStatDisplay(entry.stats, col.key)}
                  </td>
                ))}
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
