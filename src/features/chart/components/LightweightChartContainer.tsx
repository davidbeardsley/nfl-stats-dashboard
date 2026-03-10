import { useRef } from 'react';

import type { ChartInterval } from '@/lib/data/market-data/types';

import { useLightweightChart } from '@/features/chart/hooks/useLightweightChart';

interface LightweightChartContainerProps {
  interval: ChartInterval;
  symbol: string;
}

export function LightweightChartContainer({ interval, symbol }: LightweightChartContainerProps) {
  const containerRef = useRef<HTMLDivElement | null>(null);

  useLightweightChart(containerRef, { interval, symbol });

  return (
    <div
      aria-label="Chart canvas"
      className="chart-surface"
      ref={containerRef}
    />
  );
}
