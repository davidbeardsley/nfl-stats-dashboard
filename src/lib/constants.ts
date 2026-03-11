export const ESPN_BASE = 'https://site.api.espn.com/apis/site/v2/sports/football/nfl';
export const ESPN_CORE = 'https://sports.core.api.espn.com/v2/sports/football/leagues/nfl';

export const NAV_ITEMS = [
  { name: 'Scoreboard', href: '/' },
  { name: 'Standings', href: '/standings' },
  { name: 'Teams', href: '/teams' },
  { name: 'Leaders', href: '/leaders' },
  { name: 'Schedule', href: '/schedule' },
] as const;

export const WEEKS = [
  ...Array.from({ length: 18 }, (_, i) => ({ value: i + 1, label: `Week ${i + 1}` })),
  { value: 1, label: 'Wild Card', seasonType: 3 },
  { value: 2, label: 'Divisional', seasonType: 3 },
  { value: 3, label: 'Conference', seasonType: 3 },
  { value: 5, label: 'Super Bowl', seasonType: 3 },
];

export const TEAM_COLORS: Record<string, string> = {
  ARI: '#97233F', ATL: '#A71930', BAL: '#241773', BUF: '#00338D',
  CAR: '#0085CA', CHI: '#0B162A', CIN: '#FB4F14', CLE: '#311D00',
  DAL: '#041E42', DEN: '#FB4F14', DET: '#0076B6', GB: '#203731',
  HOU: '#03202F', IND: '#002C5F', JAX: '#006778', KC: '#E31837',
  LAC: '#0080C6', LAR: '#003594', LV: '#000000', MIA: '#008E97',
  MIN: '#4F2683', NE: '#002244', NO: '#D3BC8D', NYG: '#0B2265',
  NYJ: '#125740', PHI: '#004C54', PIT: '#FFB612', SEA: '#002244',
  SF: '#AA0000', TB: '#D50A0A', TEN: '#0C2340', WSH: '#5A1414',
};

export const STALE_TIME = 5 * 60 * 1000; // 5 minutes
export const SCOREBOARD_REFETCH = 30 * 1000; // 30 seconds
