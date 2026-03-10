const seedSymbols = ['AAPL', 'MSFT', 'NVDA', 'SPY'];

export function WatchlistPanel() {
  return (
    <section
      aria-label="Watchlist"
      className="panel side-panel"
    >
      <div className="panel__header">
        <span>Watchlist</span>
        <span className="panel__meta">{seedSymbols.length} symbols</span>
      </div>
      <ul className="watchlist">
        {seedSymbols.map((symbol) => (
          <li key={symbol}>{symbol}</li>
        ))}
      </ul>
    </section>
  );
}
