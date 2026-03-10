import { create } from 'zustand';

import type { ChartInterval } from '@/lib/data/market-data/types';

interface WorkspaceState {
  activeInterval: ChartInterval;
  activeSymbol: string;
  setActiveInterval: (interval: ChartInterval) => void;
  setActiveSymbol: (symbol: string) => void;
}

export const useWorkspaceStore = create<WorkspaceState>((set) => ({
  activeInterval: '1D',
  activeSymbol: 'AAPL',
  setActiveInterval: (activeInterval) => set({ activeInterval }),
  setActiveSymbol: (activeSymbol) => set({ activeSymbol }),
}));
