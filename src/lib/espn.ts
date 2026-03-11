import { ESPN_BASE } from './constants';

async function fetchJSON<T>(url: string): Promise<T> {
  const res = await fetch(url);
  if (!res.ok) throw new Error(`ESPN API error: ${res.status}`);
  return res.json();
}

// Scoreboard
export async function fetchScoreboard(week?: number, seasonType?: number) {
  const params = new URLSearchParams();
  if (week) params.set('week', String(week));
  if (seasonType) params.set('seasontype', String(seasonType));
  const qs = params.toString() ? `?${params.toString()}` : '';
  return fetchJSON<any>(`${ESPN_BASE}/scoreboard${qs}`);
}

// Standings
export async function fetchStandings(season: number = 2025) {
  return fetchJSON<any>(`${ESPN_BASE}/standings?season=${season}&seasontype=2`);
}

// All Teams
export async function fetchTeams() {
  return fetchJSON<any>(`${ESPN_BASE}/teams?limit=50`);
}

// Team Detail
export async function fetchTeamDetail(teamId: string) {
  return fetchJSON<any>(`${ESPN_BASE}/teams/${teamId}`);
}

// Team Roster
export async function fetchTeamRoster(teamId: string) {
  return fetchJSON<any>(`${ESPN_BASE}/teams/${teamId}/roster`);
}

// Team Schedule
export async function fetchTeamSchedule(teamId: string) {
  return fetchJSON<any>(`${ESPN_BASE}/teams/${teamId}/schedule`);
}

// News
export async function fetchNews() {
  return fetchJSON<any>(`${ESPN_BASE}/news?limit=20`);
}
