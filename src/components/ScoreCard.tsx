import { cn } from '@/lib/utils';

interface ScoreCardProps {
  game: any;
}

export default function ScoreCard({ game }: ScoreCardProps) {
  const competition = game.competitions[0];
  const status = competition.status;
  const isLive = status.type.state === 'in';
  const isFinal = status.type.completed;

  const away = competition.competitors.find((c: any) => c.homeAway === 'away');
  const home = competition.competitors.find((c: any) => c.homeAway === 'home');

  return (
    <div className={cn('card transition-shadow hover:shadow-md', isLive && 'border-green-500 dark:border-green-400')}>
      <div className="mb-2 flex items-center justify-between text-xs text-gray-500 dark:text-gray-400">
        <span className={cn(isLive && 'font-semibold text-green-600 dark:text-green-400')}>
          {status.type.shortDetail}
        </span>
        {competition.venue && <span>{competition.venue.fullName}</span>}
      </div>
      {[away, home].map((team: any) => {
        if (!team) return null;
        const logo = team.team.logo;
        return (
          <div key={team.team.id} className="flex items-center justify-between py-1.5">
            <div className="flex items-center gap-2">
              {logo && (
                <img src={logo} alt={team.team.abbreviation} className="h-6 w-6" />
              )}
              <span className={cn('text-sm font-medium', team.winner && 'font-bold')}>
                {team.team.shortDisplayName || team.team.displayName}
              </span>
              {team.records?.[0] && (
                <span className="text-xs text-gray-400">({team.records[0].summary})</span>
              )}
            </div>
            <span className={cn('text-lg font-bold tabular-nums', team.winner && 'text-blue-600 dark:text-blue-400')}>
              {team.score}
            </span>
          </div>
        );
      })}
    </div>
  );
}
