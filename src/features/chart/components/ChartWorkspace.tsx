import { useWorkspaceStore } from '@/lib/state/workspace-store';

import { LightweightChartContainer } from '@/features/chart/components/LightweightChartContainer';

export function ChartWorkspace() {
  const activeInterval = useWorkspaceStore((state) => state.activeInterval);
  const activeSymbol = useWorkspaceStore((state) => state.activeSymbol);

  return (
    <section
      aria-label="Chart workspace"
      className="panel chart-workspace"
    >
      <div className="panel__header">
        <span>{activeSymbol}</span>
        <span className="panel__meta">{activeInterval} seeded OHLCV</span>
      </div>
      <LightweightChartContainer
        interval={activeInterval}
        symbol={activeSymbol}
      />
    </section>
  );
}
