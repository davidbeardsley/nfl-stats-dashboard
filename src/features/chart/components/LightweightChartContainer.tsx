import { useRef } from 'react';

import type { ChartInterval, ChartSeriesType } from '@/lib/data/market-data/types';

import { useLightweightChart } from '@/features/chart/hooks/useLightweightChart';

interface LightweightChartContainerProps {
  interval: ChartInterval;
  seriesType: ChartSeriesType;
  symbol: string;
}

export function LightweightChartContainer({
  interval,
  seriesType,
  symbol,
}: LightweightChartContainerProps) {
  const containerRef = useRef<HTMLDivElement | null>(null);

  useLightweightChart(containerRef, { interval, seriesType, symbol });

  return (
    <div
      aria-label="Chart canvas"
      className="chart-surface"
      ref={containerRef}
    />
  );
}
