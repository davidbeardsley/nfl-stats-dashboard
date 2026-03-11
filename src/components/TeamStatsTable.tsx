'use client';

import { useState } from 'react';
import Link from 'next/link';
import { ArrowUpDown } from 'lucide-react';

interface TeamStatsTableProps {
  teams: any[];
  statColumns: Array<{ key: string; label: string }>;
  title: string;
}

export default function TeamStatsTable({ teams, statColumns, title }: TeamStatsTableProps) {
  const [sortKey, setSortKey] = useState(statColumns[0]?.key ?? '');
  const [sortDir, setSortDir] = useState<'asc' | 'desc'>('desc');

  function handleSort(key: string) {
    if (sortKey === key) {
      setSortDir(sortDir === 'asc' ? 'desc' : 'asc');
    } else {
      setSortKey(key);
      setSortDir('desc');
    }
  }

  const sorted = [...teams].sort((a, b) => {
    const av = Number(a[sortKey]) || 0;
    const bv = Number(b[sortKey]) || 0;
    return sortDir === 'asc' ? av - bv : bv - av;
  });

  return (
    <div className="card overflow-x-auto">
      <h3 className="mb-3 font-semibold">{title}</h3>
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b border-gray-200 dark:border-gray-700">
            <th className="pb-2 pr-4 text-left font-medium">#</th>
            <th className="pb-2 pr-4 text-left font-medium">Team</th>
            {statColumns.map((col) => (
              <th
                key={col.key}
                className="cursor-pointer pb-2 px-2 text-center font-medium whitespace-nowrap hover:text-blue-600"
                onClick={() => handleSort(col.key)}
              >
                <span className="inline-flex items-center gap-1">
                  {col.label}
                  <ArrowUpDown size={12} />
                </span>
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {sorted.map((team, idx) => (
            <tr key={team.id} className="border-b border-gray-100 hover:bg-gray-50 dark:border-gray-800 dark:hover:bg-gray-800/50">
              <td className="py-2 pr-4 text-gray-400">{idx + 1}</td>
              <td className="py-2 pr-4">
                <Link href={`/teams/${team.id}`} className="flex items-center gap-2 hover:text-blue-600">
                  {team.logo && <img src={team.logo} alt={team.abbreviation} className="h-5 w-5" />}
                  <span className="font-medium">{team.abbreviation}</span>
                </Link>
              </td>
              {statColumns.map((col) => (
                <td key={col.key} className="px-2 py-2 text-center tabular-nums">
                  {team[col.key] ?? '-'}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
