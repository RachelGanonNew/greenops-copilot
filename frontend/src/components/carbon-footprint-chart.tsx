'use client';

import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { formatCarbonFootprint } from '@/lib/utils';
import { Bar, BarChart, ResponsiveContainer, XAxis, YAxis, Tooltip } from 'recharts';

const data = [
  { name: 'Jan', value: 120 },
  { name: 'Feb', value: 110 },
  { name: 'Mar', value: 95 },
  { name: 'Apr', value: 85 },
  { name: 'May', value: 78 },
  { name: 'Jun', value: 72 },
  { name: 'Jul', value: 65 },
];

const CustomTooltip = ({ active, payload, label }: any) => {
  if (active && payload && payload.length) {
    return (
      <div className="bg-background border rounded-md p-2">
        <p className="font-medium">{label}</p>
        <p className="text-sm">{formatCarbonFootprint(payload[0].value)}</p>
      </div>
    );
  }
  return null;
};

export function CarbonFootprintChart() {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Monthly Carbon Footprint</CardTitle>
      </CardHeader>
      <CardContent className="h-[300px]">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={data}>
            <XAxis dataKey="name" />
            <YAxis />
            <Tooltip content={<CustomTooltip />} />
            <Bar dataKey="value" fill="#10b981" radius={[4, 4, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </CardContent>
    </Card>
  );
}
