import type { HistoricalBar, ChartInterval } from '@/lib/data/market-data/types';

const intervalSeconds: Record<ChartInterval, number> = {
  '1m': 60,
  '5m': 300,
  '15m': 900,
  '1h': 3_600,
  '4h': 14_400,
  '1D': 86_400,
};

function hashSymbol(symbol: string) {
  return symbol.split('').reduce((total, character) => total + character.charCodeAt(0), 0);
}

export function generateSeedBars(symbol: string, interval: ChartInterval, totalBars = 240): HistoricalBar[] {
  const seed = hashSymbol(symbol);
  const now = Math.floor(Date.now() / 1_000);
  const step = intervalSeconds[interval];
  const bars: HistoricalBar[] = [];
  let close = 90 + (seed % 170);

  for (let index = totalBars - 1; index >= 0; index -= 1) {
    const cycle = totalBars - index;
    const wave = Math.sin((cycle + seed) / 11) * 2.4;
    const drift = Math.cos((cycle + seed) / 19) * 1.1;
    const open = close;
    const nextClose = Math.max(12, open + wave + drift + ((seed % 7) - 3) * 0.08);
    const high = Math.max(open, nextClose) + 0.9 + ((cycle + seed) % 5) * 0.3;
    const low = Math.min(open, nextClose) - 0.7 - ((cycle + seed) % 3) * 0.25;
    const volumeBase = 120_000 + (seed % 40) * 4_000;
    const volume = Math.round(volumeBase + Math.abs(nextClose - open) * 45_000 + (cycle % 12) * 6_500);

    bars.push({
      close: Number(nextClose.toFixed(2)),
      high: Number(high.toFixed(2)),
      low: Number(low.toFixed(2)),
      open: Number(open.toFixed(2)),
      time: now - index * step,
      volume,
    });

    close = nextClose;
  }

  return bars;
}
