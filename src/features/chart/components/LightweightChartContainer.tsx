import { useRef } from 'react';

import { useLightweightChart } from '@/features/chart/hooks/useLightweightChart';

export function LightweightChartContainer() {
  const containerRef = useRef<HTMLDivElement | null>(null);

  useLightweightChart(containerRef);

  return (
    <div
      aria-label="Chart canvas"
      className="chart-surface"
      ref={containerRef}
    />
  );
}
