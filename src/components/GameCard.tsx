import { formatDate, cn } from '@/lib/utils';

interface GameCardProps {
  game: any;
}

export default function GameCard({ game }: GameCardProps) {
  const competition = game.competitions[0];
  const status = competition.status;
  const isFinal = status.type.completed;

  const away = competition.competitors.find((c: any) => c.homeAway === 'away');
  const home = competition.competitors.find((c: any) => c.homeAway === 'home');

  return (
    <div className="card">
      <div className="mb-2 text-xs text-gray-500 dark:text-gray-400">
        {formatDate(game.date)}
      </div>
      {[away, home].map((team: any) => {
        if (!team) return null;
        return (
          <div key={team.team.id} className="flex items-center justify-between py-1">
            <div className="flex items-center gap-2">
              {team.team.logo && <img src={team.team.logo} alt={team.team.abbreviation} className="h-5 w-5" />}
              <span className={cn('text-sm', team.winner && 'font-bold')}>{team.team.shortDisplayName || team.team.displayName}</span>
            </div>
            {isFinal && (
              <span className={cn('text-sm font-bold tabular-nums', team.winner && 'text-blue-600 dark:text-blue-400')}>
                {team.score}
              </span>
            )}
          </div>
        );
      })}
      <div className="mt-1 text-xs text-gray-400">{status.type.shortDetail}</div>
    </div>
  );
}
