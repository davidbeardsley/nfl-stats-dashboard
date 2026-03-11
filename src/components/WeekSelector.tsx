'use client';

import { cn } from '@/lib/utils';

interface WeekSelectorProps {
  selectedWeek: number;
  selectedSeasonType: number;
  onSelect: (week: number, seasonType: number) => void;
}

const REGULAR_WEEKS = Array.from({ length: 18 }, (_, i) => i + 1);
const PLAYOFF_WEEKS = [
  { week: 1, label: 'WC', seasonType: 3 },
  { week: 2, label: 'DIV', seasonType: 3 },
  { week: 3, label: 'CONF', seasonType: 3 },
  { week: 5, label: 'SB', seasonType: 3 },
];

export default function WeekSelector({ selectedWeek, selectedSeasonType, onSelect }: WeekSelectorProps) {
  return (
    <div className="flex flex-wrap gap-1">
      {REGULAR_WEEKS.map((w) => (
        <button
          key={`reg-${w}`}
          onClick={() => onSelect(w, 2)}
          className={cn(
            'rounded-lg px-2.5 py-1.5 text-xs font-medium transition-colors',
            selectedWeek === w && selectedSeasonType === 2
              ? 'bg-blue-600 text-white'
              : 'bg-gray-100 hover:bg-gray-200 dark:bg-gray-800 dark:hover:bg-gray-700'
          )}
        >
          {w}
        </button>
      ))}
      <span className="mx-1 self-center text-xs text-gray-400">|</span>
      {PLAYOFF_WEEKS.map((pw) => (
        <button
          key={`po-${pw.week}`}
          onClick={() => onSelect(pw.week, pw.seasonType)}
          className={cn(
            'rounded-lg px-2.5 py-1.5 text-xs font-medium transition-colors',
            selectedWeek === pw.week && selectedSeasonType === pw.seasonType
              ? 'bg-blue-600 text-white'
              : 'bg-gray-100 hover:bg-gray-200 dark:bg-gray-800 dark:hover:bg-gray-700'
          )}
        >
          {pw.label}
        </button>
      ))}
    </div>
  );
}
