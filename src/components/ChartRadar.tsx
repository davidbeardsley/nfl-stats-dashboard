'use client';

import { RadarChart, Radar, PolarGrid, PolarAngleAxis, PolarRadiusAxis, ResponsiveContainer, Tooltip } from 'recharts';

interface ChartRadarProps {
  data: Array<{ subject: string; value: number; fullMark?: number }>;
  color?: string;
  height?: number;
}

export default function ChartRadar({ data, color = '#3b82f6', height = 300 }: ChartRadarProps) {
  return (
    <ResponsiveContainer width="100%" height={height}>
      <RadarChart data={data} cx="50%" cy="50%" outerRadius="80%">
        <PolarGrid className="stroke-gray-200 dark:stroke-gray-700" />
        <PolarAngleAxis dataKey="subject" tick={{ fontSize: 12 }} />
        <PolarRadiusAxis tick={{ fontSize: 10 }} />
        <Tooltip />
        <Radar dataKey="value" stroke={color} fill={color} fillOpacity={0.3} />
      </RadarChart>
    </ResponsiveContainer>
  );
}
