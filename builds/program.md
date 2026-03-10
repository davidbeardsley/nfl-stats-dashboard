# TradingView Clone
## What to build
Build a production-grade single-page trading terminal that feels comparable to a lightweight TradingView experience, not a static chart demo. Use a modern React + TypeScript frontend with Vite, a professional charting core, responsive dockable/resizable workspace panels, symbol search, watchlists, interval controls, multi-pane chart layouts, technical indicators, drawing/annotation tools, market overview widgets, and a realistic data layer that supports both seeded historical OHLCV data and live streaming updates through a clean adapter boundary.

The application should open into a polished trading workspace with a primary candlestick chart, volume pane, crosshair, time/price scales, symbol header, timeframe selector, chart-type switching, comparison overlays, and a right/left panel system for watchlists, details, or orders. Users should be able to add/remove indicators, place drawing primitives such as trend lines and horizontal levels, toggle themes, save workspace state locally, and recover the full session on reload. The architecture should make it straightforward to swap the mock/live data adapter for a real market-data provider later without rewriting UI state or chart orchestration.

Use a professional frontend stack: React 19, TypeScript 5, Vite 7, `lightweight-charts` 5.x as the chart engine, `@tanstack/react-query` for server-state/data synchronization, `zustand` for local workspace state, and `react-resizable-panels` for panel layout. Favor a modular chart domain layer over one large component.

## Success criteria
- [x] Create a Vite React TypeScript application scaffold with strict TypeScript, ESLint, and a maintainable src structure for app shell, features, charting, data adapters, state, UI primitives, and tests.
- [x] Define package manifests and scripts for development, linting, typechecking, unit/integration testing, and production build output.
- [x] Implement a desktop-first but mobile-tolerant application shell with top toolbar, symbol/search region, central chart workspace, collapsible side panels, and status/footer areas.
- [x] Implement a resizable multi-panel layout using `react-resizable-panels`, including persisted panel sizes and collapsed state across reloads.
- [ ] Build a chart container around `lightweight-charts` with proper lifecycle management, resize handling, cleanup, and React-safe integration boundaries.
- [ ] Render a primary candlestick series with realistic seeded OHLCV data and a synchronized volume pane beneath the price pane.
- [ ] Support at least these chart intervals from a shared model: `1m`, `5m`, `15m`, `1h`, `4h`, `1D`.
- [ ] Support switching between candlestick, line, and area chart presentations without breaking indicator or overlay state.
- [ ] Implement crosshair synchronization, visible range persistence, and live last-price updates in the chart header.
- [ ] Provide symbol switching from a searchable instrument list with debounced input, keyboard navigation, and loading/error states.
- [ ] Implement a watchlist feature with add/remove/reorder behavior and persisted local storage state.
- [ ] Define a market-data adapter interface that separates the UI from data sourcing and supports historical fetch plus streaming subscribe/unsubscribe methods.
- [ ] Ship a mock market-data provider that returns deterministic historical candles for multiple symbols and emits simulated tick/last-trade updates on an interval.
- [ ] Wire market data through `@tanstack/react-query` for cache-aware historical loading keyed by symbol and interval.
- [ ] Merge streaming updates into the active chart state without full re-render or chart recreation.
- [ ] Add at least three indicators with independent toggles and settings: SMA, EMA, and RSI.
- [ ] Render RSI in its own pane and keep indicator calculations synchronized with interval and symbol changes.
- [ ] Add comparison/overlay support so a second symbol can be plotted on the main chart as a distinct series.
- [ ] Implement drawing tools for at least horizontal line, vertical marker, and trend line annotations.
- [ ] Persist drawings per symbol and interval, and restore them when the user returns to the same context.
- [ ] Add event markers or trade markers on the chart using the chart library marker API.
- [ ] Build a symbol details side panel with summary stats such as last price, change, day range, and mock volume profile/highlights derived from available data.
- [ ] Build a compact order ticket UI with buy/sell forms, validation, and local paper-trading order history persistence.
- [ ] Surface application-level loading, empty, and error states that are intentional and visually integrated rather than default browser text.
- [ ] Implement a theme system with at least dark and light trading themes, CSS variables, and chart color synchronization.
- [ ] Use a typography/color/motion system that feels deliberate and terminal-like rather than generic SaaS boilerplate.
- [ ] Ensure keyboard-accessible controls for toolbar actions, watchlist navigation, dialogs/popovers, and drawing tool selection.
- [ ] Make the workspace usable at common laptop widths and on narrow screens with sensible panel collapse behavior.
- [ ] Persist workspace preferences locally, including theme, active symbol, interval, selected indicators, watchlist, panel layout, and drawings.
- [ ] Add unit tests for indicator calculations and key state adapters.
- [ ] Add component/integration tests for symbol switching, interval switching, workspace persistence, and order ticket validation.
- [ ] Add at least one end-to-end browser test that verifies core chart workspace behavior from app load through symbol change and settings persistence.
- [ ] Ensure `npm run check` passes via a script that covers lint, typecheck, unit/integration tests, and production build.

## Constraints
- Use ASCII-safe source and output.
- Keep the project self-contained inside `D:\builder`; do not depend on external services for core functionality.
- Do not build this as a static mockup; the app needs a real state model, real chart integration, and a replaceable data-provider boundary.
- Prefer composition and domain modules over one monolithic chart component.
- Treat performance as a requirement: avoid unnecessary chart recreation, avoid full-series resets on incremental updates, and debounce expensive UI/data transitions.
- Persist only to local browser storage for this version; no authentication or backend database is required.
- Use real libraries for charting, data caching, layout, and testing rather than custom hacks.
- Keep the implementation ready for a future live provider swap by isolating mock data generation behind interfaces.

## Files in scope
- `package.json`
- `package-lock.json`
- `tsconfig.json`
- `vite.config.ts`
- `vitest.config.ts`
- `playwright.config.ts`
- `index.html`
- `src/main.tsx`
- `src/app/**/*`
- `src/features/chart/**/*`
- `src/features/watchlist/**/*`
- `src/features/orders/**/*`
- `src/features/symbol-search/**/*`
- `src/features/indicators/**/*`
- `src/features/drawings/**/*`
- `src/features/workspace/**/*`
- `src/lib/data/**/*`
- `src/lib/state/**/*`
- `src/lib/ui/**/*`
- `src/lib/utils/**/*`
- `src/styles/**/*`
- `tests/**/*`
- `public/**/*`

## Test command
`npm run check`

## Notes
Research commands required by the planner were attempted with shell:

```powershell
npm.cmd view react version
npm.cmd view lightweight-charts version
npm.cmd view @tanstack/react-query version
```

Those registry lookups timed out in this environment, so library selection below is grounded in official documentation APIs instead of unverified package guesses.

Official API snippets used to shape the plan:

`lightweight-charts` docs:
```ts
import { AreaSeries, BarSeries, BaselineSeries, createChart } from 'lightweight-charts';
const chart = createChart(container);
const areaSeries = chart.addSeries(AreaSeries);
```
Source: https://tradingview.github.io/lightweight-charts/docs/5.0

`lightweight-charts` panes example:
```ts
const candlestickSeries = chart.addSeries(CandlestickSeries, {
  upColor: '#26a69a', downColor: '#ef5350'
}, 1);
```
Source: https://tradingview.github.io/lightweight-charts/tutorials/how_to/panes

`lightweight-charts` markers example:
```ts
createSeriesMarkers(series, [
  { time, position: 'aboveBar', color: '#f68410', shape: 'circle', text: 'A' },
]);
```
Source: https://tradingview.github.io/lightweight-charts/tutorials/how_to/series-markers

TanStack Query docs:
```ts
const info = useQuery({ queryKey: ['todos'], queryFn: fetchTodoList });
```
Source: https://tanstack.com/query/v5/docs/framework/react/guides/queries

Vite docs note that `vite.new/{template}` supports a `react-ts` template, which matches the intended scaffold choice.
Source: https://vite.dev
