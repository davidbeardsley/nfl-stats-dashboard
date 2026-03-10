import { LightweightChartContainer } from '@/features/chart/components/LightweightChartContainer';

export function ChartWorkspace() {
  return (
    <section
      aria-label="Chart workspace"
      className="panel chart-workspace"
    >
      <div className="panel__header">
        <span>Chart Workspace</span>
        <span className="panel__meta">Awaiting chart integration</span>
      </div>
      <LightweightChartContainer />
    </section>
  );
}
