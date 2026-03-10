import { useEffect } from 'react';
import type { RefObject } from 'react';

import {
  AreaSeries,
  CrosshairMode,
  createChart,
  type IChartApi,
} from 'lightweight-charts';

function resizeChart(chart: IChartApi, container: HTMLDivElement) {
  chart.applyOptions({
    width: container.clientWidth,
    height: container.clientHeight,
  });
}

export function useLightweightChart(containerRef: RefObject<HTMLDivElement | null>) {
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

    const placeholderSeries = chart.addSeries(AreaSeries, {
      bottomColor: 'rgba(77, 163, 255, 0.01)',
      lineColor: '#4da3ff',
      lineWidth: 2,
      topColor: 'rgba(77, 163, 255, 0.18)',
    });

    placeholderSeries.setData([]);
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
  }, [containerRef]);
}
