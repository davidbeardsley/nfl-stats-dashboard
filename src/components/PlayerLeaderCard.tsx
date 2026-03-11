'use client';

interface PlayerLeaderCardProps {
  title: string;
  leaders: any[];
  statLabel: string;
}

export default function PlayerLeaderCard({ title, leaders, statLabel }: PlayerLeaderCardProps) {
  return (
    <div className="card">
      <h3 className="mb-3 font-semibold">{title}</h3>
      <div className="space-y-2">
        {leaders.map((leader: any, idx: number) => {
          const athlete = leader.athlete || leader;
          return (
            <div key={athlete.id || idx} className="flex items-center justify-between rounded-lg p-2 hover:bg-gray-50 dark:hover:bg-gray-800/50">
              <div className="flex items-center gap-3">
                <span className="w-6 text-center text-sm text-gray-400">{idx + 1}</span>
                {athlete.headshot?.href && (
                  <img src={athlete.headshot.href} alt={athlete.displayName} className="h-8 w-8 rounded-full" />
                )}
                <div>
                  <p className="text-sm font-medium">{athlete.displayName}</p>
                  <p className="text-xs text-gray-500">
                    {athlete.team?.abbreviation} - {athlete.position?.abbreviation}
                  </p>
                </div>
              </div>
              <div className="text-right">
                <p className="text-sm font-bold tabular-nums">{leader.displayValue || leader.value}</p>
                <p className="text-xs text-gray-500">{statLabel}</p>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
