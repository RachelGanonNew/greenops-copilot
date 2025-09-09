'use client';

import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Icons } from '@/components/icons';
import { formatCurrency, formatCarbonFootprint } from '@/lib/utils';

interface StatCardProps {
  title: string;
  value: string | number;
  description: string;
  icon: keyof typeof Icons;
  trend?: {
    value: number;
    label: string;
    isPositive: boolean;
  };
}

export function StatCard({ title, value, description, icon, trend }: StatCardProps) {
  const Icon = Icons[icon];
  
  return (
    <Card>
      <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
        <CardTitle className="text-sm font-medium">{title}</CardTitle>
        <Icon className="h-4 w-4 text-muted-foreground" />
      </CardHeader>
      <CardContent>
        <div className="text-2xl font-bold">{value}</div>
        <p className="text-xs text-muted-foreground">{description}</p>
        {trend && (
          <div className={`mt-2 flex items-center text-xs ${trend.isPositive ? 'text-green-500' : 'text-red-500'}`}>
            {trend.isPositive ? (
              <Icons.trendingUp className="mr-1 h-3 w-3" />
            ) : (
              <Icons.trendingDown className="mr-1 h-3 w-3" />
            )}
            {trend.value}% {trend.label}
          </div>
        )}
      </CardContent>
    </Card>
  );
}

interface DashboardStatsProps {
  monthlySpending: number;
  carbonFootprint: number;
  savingsPercentage: number;
  transactionsCount: number;
}

export function DashboardStats({
  monthlySpending,
  carbonFootprint,
  savingsPercentage,
  transactionsCount,
}: DashboardStatsProps) {
  const isSaving = savingsPercentage > 0;
  
  return (
    <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
      <StatCard
        icon="dollarSign"
        title="Monthly Spending"
        value={formatCurrency(monthlySpending)}
        description="+10% from last month"
        trend={{
          value: 10,
          label: 'from last month',
          isPositive: false,
        }}
      />
      <StatCard
        icon="footprint"
        title="Carbon Footprint"
        value={formatCarbonFootprint(carbonFootprint)}
        description="Monthly average"
        trend={{
          value: Math.abs(savingsPercentage),
          label: isSaving ? 'reduction' : 'increase',
          isPositive: isSaving,
        }}
      />
      <StatCard
        icon="leaf"
        title="Carbon Savings"
        value={`${Math.abs(savingsPercentage)}%`}
        description={isSaving ? 'vs last month' : 'vs last month'}
        trend={{
          value: Math.abs(savingsPercentage),
          label: isSaving ? 'improvement' : 'decline',
          isPositive: isSaving,
        }}
      />
      <StatCard
        icon="receipt"
        title="Transactions"
        value={transactionsCount}
        description="This month"
        trend={{
          value: 5,
          label: 'from last month',
          isPositive: true,
        }}
      />
    </div>
  );
}
