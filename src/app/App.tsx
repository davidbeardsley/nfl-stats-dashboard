import { LayoutShell } from '@/lib/ui/layout-shell';

import { ChartWorkspace } from '@/features/chart/components/ChartWorkspace';
import { OrderTicketPanel } from '@/features/orders/components/OrderTicketPanel';
import { SymbolSearchBar } from '@/features/symbol-search/components/SymbolSearchBar';
import { WatchlistPanel } from '@/features/watchlist/components/WatchlistPanel';
import { StatusBar } from '@/features/workspace/components/StatusBar';

export function App() {
  return (
    <LayoutShell
      chart={<ChartWorkspace />}
      footer={<StatusBar />}
      leftSidebar={<WatchlistPanel />}
      leftSidebarName="Watchlist"
      rightSidebar={<OrderTicketPanel />}
      rightSidebarName="Orders"
      toolbar={<SymbolSearchBar />}
    />
  );
}
