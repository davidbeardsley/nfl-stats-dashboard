export function formatRecord(stats: Array<{ name: string; displayValue: string }>): string {
  const wins = stats.find(s => s.name === 'wins')?.displayValue ?? '0';
  const losses = stats.find(s => s.name === 'losses')?.displayValue ?? '0';
  const ties = stats.find(s => s.name === 'ties')?.displayValue ?? '0';
  return ties === '0' ? `${wins}-${losses}` : `${wins}-${losses}-${ties}`;
}

export function getStatValue(stats: Array<{ name: string; value: number }>, name: string): number {
  return stats.find(s => s.name === name)?.value ?? 0;
}

export function getStatDisplay(stats: Array<{ name: string; displayValue: string }>, name: string): string {
  return stats.find(s => s.name === name)?.displayValue ?? '-';
}

export function formatDate(dateString: string): string {
  const date = new Date(dateString);
  return date.toLocaleDateString('en-US', {
    weekday: 'short',
    month: 'short',
    day: 'numeric',
    hour: 'numeric',
    minute: '2-digit',
  });
}

export function cn(...classes: (string | boolean | undefined | null)[]): string {
  return classes.filter(Boolean).join(' ');
}
