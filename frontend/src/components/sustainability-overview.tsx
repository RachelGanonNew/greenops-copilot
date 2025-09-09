'use client';

import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { formatCarbonFootprint, formatCurrency } from '@/lib/utils';
import { useCarbonFootprint } from '@/hooks/use-carbon-footprint';
import { useTransactions } from '@/hooks/use-transactions';
import { Icons } from '@/components/icons';
import { Skeleton } from '@/components/ui/skeleton';

interface SustainabilityOverviewProps {
  userId: string;
}

export function SustainabilityOverview({ userId }: SustainabilityOverviewProps) {
  const { data: footprint, isLoading: isLoadingFootprint } = useCarbonFootprint(userId);
  const { data: transactions = [], isLoading: isLoadingTransactions } = useTransactions(userId);

  // Calculate sustainability metrics
  const totalCarbon = footprint?.total_kg || 0;
  const monthlyAverage = totalCarbon / 3; // Assuming 3 months of data
  
  const sustainableTransactions = transactions.filter(
    t => t.sustainability_impact?.is_eco_friendly
  ).length;
  const sustainabilityRate = transactions.length > 0 
    ? Math.round((sustainableTransactions / transactions.length) * 100) 
    : 0;

  // Calculate water and waste metrics
  const totalWaterUsage = transactions.reduce((sum, t) => {
    return sum + (t.sustainability_impact?.water_usage_liters || 0);
  }, 0);
  
  const totalWasteGenerated = transactions.reduce((sum, t) => {
    return sum + (t.sustainability_impact?.waste_generated_kg || 0);
  }, 0);

  const metrics = [
    {
      title: 'Carbon Footprint',
      value: formatCarbonFootprint(totalCarbon),
      description: `${formatCarbonFootprint(monthlyAverage)} monthly average`,
      icon: Icons.footprint,
      trend: 'down',
      trendValue: '12%',
    },
    {
      title: 'Sustainable Purchases',
      value: `${sustainabilityRate}%`,
      description: `${sustainableTransactions} of ${transactions.length} transactions`,
      icon: Icons.leaf,
      trend: 'up',
      trendValue: '8%',
    },
    {
      title: 'Water Usage',
      value: `${totalWaterUsage.toLocaleString()}L`,
      description: 'Total water consumed',
      icon: Icons.droplet,
      trend: 'down',
      trendValue: '5%',
    },
    {
      title: 'Waste Generated',
      value: `${totalWasteGenerated.toFixed(1)}kg`,
      description: 'Total waste produced',
      icon: Icons.trash2,
      trend: 'down',
      trendValue: '3%',
    },
  ];

  if (isLoadingFootprint || isLoadingTransactions) {
    return (
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        {[1, 2, 3, 4].map((i) => (
          <Card key={i}>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <Skeleton className="h-4 w-3/4" />
              <Skeleton className="h-4 w-4" />
            </CardHeader>
            <CardContent>
              <Skeleton className="h-8 w-1/2 mb-2" />
              <Skeleton className="h-4 w-3/4" />
            </CardContent>
          </Card>
        ))}
      </div>
    );
  }

  return (
    <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
      {metrics.map((metric) => (
        <Card key={metric.title}>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">
              {metric.title}
            </CardTitle>
            <metric.icon className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{metric.value}</div>
            <p className="text-xs text-muted-foreground">{metric.description}</p>
            <div className={`mt-2 flex items-center text-xs ${
              metric.trend === 'up' ? 'text-green-500' : 'text-red-500'
            }`}>
              {metric.trend === 'up' ? (
                <Icons.trendingUp className="h-4 w-4 mr-1" />
              ) : (
                <Icons.trendingDown className="h-4 w-4 mr-1" />
              )}
              {metric.trendValue} from last month
            </div>
          </CardContent>
        </Card>
      ))}
    </div>
  );
}
