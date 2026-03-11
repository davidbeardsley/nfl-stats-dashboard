export interface Team {
  id: string;
  name: string;
  abbreviation: string;
  displayName: string;
  shortDisplayName: string;
  color: string;
  alternateColor: string;
  logo: string;
  location: string;
  record?: string;
}

export interface Competitor {
  id: string;
  team: Team;
  score: string;
  homeAway: 'home' | 'away';
  winner?: boolean;
  records?: Array<{ summary: string; type: string }>;
  linescores?: Array<{ value: number }>;
}

export interface Competition {
  id: string;
  date: string;
  venue: { fullName: string; address?: { city: string; state: string } };
  competitors: Competitor[];
  status: {
    type: { id: string; name: string; state: string; completed: boolean; description: string; shortDetail: string };
    period: number;
    displayClock: string;
  };
}

export interface Game {
  id: string;
  date: string;
  name: string;
  shortName: string;
  competitions: Competition[];
  status: Competition['status'];
}

export interface StandingsEntry {
  team: Team;
  stats: Array<{ name: string; displayValue: string; value: number }>;
}

export interface StandingsGroup {
  name: string;
  entries: StandingsEntry[];
}

export interface Division {
  name: string;
  entries: StandingsEntry[];
}

export interface Conference {
  name: string;
  divisions: Division[];
}

export interface PlayerLeader {
  displayName: string;
  athlete: {
    id: string;
    displayName: string;
    headshot?: string;
    team?: { abbreviation: string };
    position?: { abbreviation: string };
  };
  displayValue: string;
  value: number;
}

export interface LeaderCategory {
  name: string;
  displayName: string;
  leaders: PlayerLeader[];
}

export interface RosterEntry {
  id: string;
  displayName: string;
  jersey?: string;
  position: { abbreviation: string; displayName: string };
  age?: number;
  height?: string;
  weight?: number;
  experience?: { years: number };
  college?: { name: string };
}

export interface ScheduleEvent {
  id: string;
  date: string;
  name: string;
  shortName: string;
  competitions: Competition[];
  status: Competition['status'];
}

export interface TeamStats {
  id: string;
  name: string;
  abbreviation: string;
  logo: string;
  color: string;
  pointsFor: number;
  pointsAgainst: number;
  totalYards: number;
  turnovers: number;
  wins: number;
  losses: number;
}

export type SortDirection = 'asc' | 'desc';
export type SortConfig<T extends string = string> = { key: T; direction: SortDirection };
