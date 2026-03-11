'use client';

import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

interface ChartBarProps {
  data: Array<{ name: string; value: number; fill?: string }>;
  dataKey?: string;
  color?: string;
  height?: number;
}

export default function ChartBar({ data, dataKey = 'value', color = '#3b82f6', height = 300 }: ChartBarProps) {
  return (
    <ResponsiveContainer width="100%" height={height}>
      <BarChart data={data} margin={{ top: 5, right: 20, left: 0, bottom: 5 }}>
        <CartesianGrid strokeDasharray="3 3" className="stroke-gray-200 dark:stroke-gray-700" />
        <XAxis dataKey="name" tick={{ fontSize: 12 }} className="fill-gray-600 dark:fill-gray-400" />
        <YAxis tick={{ fontSize: 12 }} className="fill-gray-600 dark:fill-gray-400" />
        <Tooltip
          contentStyle={{ backgroundColor: 'var(--tooltip-bg, #fff)', border: '1px solid #e5e7eb', borderRadius: '8px' }}
        />
        <Bar dataKey={dataKey} fill={color} radius={[4, 4, 0, 0]} />
      </BarChart>
    </ResponsiveContainer>
  );
}
