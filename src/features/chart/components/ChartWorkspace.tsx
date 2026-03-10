import { chartSeriesTypes } from '@/lib/data/market-data/types';
import { useWorkspaceStore } from '@/lib/state/workspace-store';

import { LightweightChartContainer } from '@/features/chart/components/LightweightChartContainer';

export function ChartWorkspace() {
  const activeInterval = useWorkspaceStore((state) => state.activeInterval);
  const activeSymbol = useWorkspaceStore((state) => state.activeSymbol);
  const chartSeriesType = useWorkspaceStore((state) => state.chartSeriesType);
  const setChartSeriesType = useWorkspaceStore((state) => state.setChartSeriesType);

  return (
    <section
      aria-label="Chart workspace"
      className="panel chart-workspace"
    >
      <div className="panel__header">
        <div>
          <span>{activeSymbol}</span>
          <span className="panel__meta">{activeInterval} seeded OHLCV</span>
        </div>
        <div
          aria-label="Chart type"
          className="chart-type-switcher"
          role="toolbar"
        >
          {chartSeriesTypes.map((seriesType) => (
            <button
              aria-pressed={seriesType === chartSeriesType}
              className={`chart-type-switcher__button${seriesType === chartSeriesType ? ' chart-type-switcher__button--active' : ''}`}
              key={seriesType}
              onClick={() => setChartSeriesType(seriesType)}
              type="button"
            >
              {seriesType}
            </button>
          ))}
        </div>
      </div>
      <LightweightChartContainer
        interval={activeInterval}
        seriesType={chartSeriesType}
        symbol={activeSymbol}
      />
    </section>
  );
}
