import { chartIntervals } from '@/lib/data/market-data/types';
import { useWorkspaceStore } from '@/lib/state/workspace-store';

export function SymbolSearchBar() {
  const activeInterval = useWorkspaceStore((state) => state.activeInterval);
  const setActiveInterval = useWorkspaceStore((state) => state.setActiveInterval);

  return (
    <div className="toolbar">
      <div>
        <p className="toolbar__eyebrow">Workspace</p>
        <h1>Trading Terminal</h1>
      </div>
      <label className="search-field">
        <span className="search-field__label">Symbol</span>
        <input
          aria-label="Search symbol"
          name="symbol"
          placeholder="Search instruments"
          type="search"
        />
      </label>
      <div
        aria-label="Chart intervals"
        className="interval-strip"
        role="toolbar"
      >
        {chartIntervals.map((interval) => (
          <button
            aria-pressed={interval === activeInterval}
            className={`interval-strip__button${interval === activeInterval ? ' interval-strip__button--active' : ''}`}
            key={interval}
            onClick={() => setActiveInterval(interval)}
            type="button"
          >
            {interval}
          </button>
        ))}
      </div>
    </div>
  );
}
