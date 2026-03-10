import { create } from 'zustand';

import type { ChartInterval, ChartSeriesType } from '@/lib/data/market-data/types';

interface WorkspaceState {
  activeInterval: ChartInterval;
  activeSymbol: string;
  chartSeriesType: ChartSeriesType;
  setActiveInterval: (interval: ChartInterval) => void;
  setActiveSymbol: (symbol: string) => void;
  setChartSeriesType: (seriesType: ChartSeriesType) => void;
}

export const useWorkspaceStore = create<WorkspaceState>((set) => ({
  activeInterval: '1D',
  activeSymbol: 'AAPL',
  chartSeriesType: 'candlestick',
  setActiveInterval: (activeInterval) => set({ activeInterval }),
  setActiveSymbol: (activeSymbol) => set({ activeSymbol }),
  setChartSeriesType: (chartSeriesType) => set({ chartSeriesType }),
}));
