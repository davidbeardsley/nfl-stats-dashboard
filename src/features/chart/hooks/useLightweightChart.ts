import { useEffect } from 'react';
import type { RefObject } from 'react';

import {
  AreaSeries,
  CandlestickSeries,
  CrosshairMode,
  HistogramSeries,
  LineSeries,
  createChart,
  type AreaData,
  type CandlestickData,
  type HistogramData,
  type IChartApi,
  type LineData,
  type UTCTimestamp,
} from 'lightweight-charts';

import { generateSeedBars } from '@/lib/data/market-data/seed-bars';
import type { ChartInterval, ChartSeriesType } from '@/lib/data/market-data/types';

interface UseLightweightChartOptions {
  interval: ChartInterval;
  seriesType: ChartSeriesType;
  symbol: string;
}

function resizeChart(chart: IChartApi, container: HTMLDivElement) {
  chart.applyOptions({
    width: container.clientWidth,
    height: container.clientHeight,
  });
}

export function useLightweightChart(
  containerRef: RefObject<HTMLDivElement | null>,
  options: UseLightweightChartOptions,
) {
  useEffect(() => {
    const container = containerRef.current;

    if (!container) {
      return undefined;
    }

    const chart = createChart(container, {
      autoSize: false,
      crosshair: {
        mode: CrosshairMode.Normal,
      },
      grid: {
        horzLines: {
          color: 'rgba(82, 113, 168, 0.18)',
        },
        vertLines: {
          color: 'rgba(82, 113, 168, 0.18)',
        },
      },
      layout: {
        background: {
          color: '#09101c',
        },
        textColor: '#d9e2f2',
      },
      rightPriceScale: {
        borderColor: 'rgba(138, 160, 193, 0.2)',
      },
      timeScale: {
        borderColor: 'rgba(138, 160, 193, 0.2)',
        timeVisible: true,
      },
    });

    const bars = generateSeedBars(options.symbol, options.interval);
    const candlestickData: CandlestickData<UTCTimestamp>[] = bars.map((bar) => ({
      close: bar.close,
      high: bar.high,
      low: bar.low,
      open: bar.open,
      time: bar.time as UTCTimestamp,
    }));
    const volumeData: HistogramData<UTCTimestamp>[] = bars.map((bar) => ({
      color: bar.close >= bar.open ? 'rgba(52, 211, 153, 0.75)' : 'rgba(248, 113, 113, 0.75)',
      time: bar.time as UTCTimestamp,
      value: bar.volume,
    }));
    const lineData: LineData<UTCTimestamp>[] = bars.map((bar) => ({
      time: bar.time as UTCTimestamp,
      value: bar.close,
    }));
    const areaData: AreaData<UTCTimestamp>[] = lineData;
    if (options.seriesType === 'candlestick') {
      const candlestickSeries = chart.addSeries(
        CandlestickSeries,
        {
          borderDownColor: '#f87171',
          borderUpColor: '#34d399',
          downColor: '#f87171',
          wickDownColor: '#f87171',
          wickUpColor: '#34d399',
          upColor: '#34d399',
        },
        0,
      );

      candlestickSeries.setData(candlestickData);
    } else if (options.seriesType === 'line') {
      const lineSeries = chart.addSeries(
        LineSeries,
        {
          color: '#4da3ff',
          lineWidth: 2,
        },
        0,
      );

      lineSeries.setData(lineData);
    } else {
      const areaSeries = chart.addSeries(
        AreaSeries,
        {
          bottomColor: 'rgba(77, 163, 255, 0.03)',
          lineColor: '#4da3ff',
          lineWidth: 2,
          topColor: 'rgba(77, 163, 255, 0.22)',
        },
        0,
      );

      areaSeries.setData(areaData);
    }
    const volumeSeries = chart.addSeries(
      HistogramSeries,
      {
        color: 'rgba(77, 163, 255, 0.72)',
        priceFormat: {
          type: 'volume',
        },
      },
      1,
    );

    volumeSeries.setData(volumeData);
    chart.timeScale().fitContent();
    resizeChart(chart, container);

    const resizeObserver = typeof ResizeObserver === 'undefined'
      ? null
      : new ResizeObserver(() => resizeChart(chart, container));

    resizeObserver?.observe(container);

    const handleWindowResize = () => resizeChart(chart, container);
    window.addEventListener('resize', handleWindowResize);

    return () => {
      resizeObserver?.disconnect();
      window.removeEventListener('resize', handleWindowResize);
      chart.remove();
    };
  }, [containerRef, options.interval, options.seriesType, options.symbol]);
}
