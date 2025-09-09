import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Icons } from './icons';

type OverviewProps = {
  data: Array<{
    name: string;
    value: number;
  }>;
};

export function Overview({ data }: OverviewProps) {
  // Calculate total for percentage calculations
  const total = data.reduce((sum, item) => sum + item.value, 0);

  // Colors for different categories
  const colors = [
    'bg-blue-500',
    'bg-green-500',
    'bg-yellow-500',
    'bg-red-500',
    'bg-purple-500',
  ];

  return (
    <Card>
      <CardHeader>
        <CardTitle>Carbon Footprint Overview</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="space-y-4">
          {data.map((item, index) => {
            const percentage = total > 0 ? (item.value / total) * 100 : 0;
            return (
              <div key={item.name} className="space-y-1">
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-2">
                    <div className={`h-3 w-3 rounded-full ${colors[index % colors.length]}`} />
                    <span className="text-sm font-medium capitalize">
                      {item.name}
                    </span>
                  </div>
                  <span className="text-sm text-muted-foreground">
                    {item.value.toFixed(1)} kg
                  </span>
                </div>
                <div className="h-2 w-full bg-gray-200 rounded-full overflow-hidden">
                  <div
                    className={`h-full ${colors[index % colors.length]}`}
                    style={{ width: `${percentage}%` }}
                  />
                </div>
              </div>
            );
          })}
        </div>
      </CardContent>
    </Card>
  );
}
