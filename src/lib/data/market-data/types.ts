export type ChartInterval = '1m' | '5m' | '15m' | '1h' | '4h' | '1D';
export type ChartSeriesType = 'candlestick' | 'line' | 'area';

export const chartIntervals: ChartInterval[] = ['1m', '5m', '15m', '1h', '4h', '1D'];
export const chartSeriesTypes: ChartSeriesType[] = ['candlestick', 'line', 'area'];

export interface SymbolDescriptor {
  symbol: string;
  name: string;
  exchange: string;
}

export interface HistoricalBar {
  time: number;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
}
