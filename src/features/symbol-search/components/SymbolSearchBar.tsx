export function SymbolSearchBar() {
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
    </div>
  );
}
