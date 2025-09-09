'use client';

import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Progress } from '@/components/ui/progress';
import { Icons } from '@/components/icons';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { formatCurrency, formatCarbonFootprint } from '@/lib/utils';

interface SustainabilityInsightsProps {
  monthlyFootprint: number;
  monthlyBudget: number;
  comparison: {
    average: number;
    bestInClass: number;
  };
  topCategories: Array<{
    name: string;
    amount: number;
    percentage: number;
  }>;
  recommendations: Array<{
    id: string;
    title: string;
    impact: string;
    action: string;
    icon: keyof typeof Icons;
  }>;
}

export function SustainabilityInsights({
  monthlyFootprint,
  monthlyBudget,
  comparison,
  topCategories,
  recommendations,
}: SustainabilityInsightsProps) {
  const progress = Math.min((monthlyFootprint / monthlyBudget) * 100, 100);
  const isOverBudget = monthlyFootprint > monthlyBudget;
  const remainingBudget = Math.max(0, monthlyBudget - monthlyFootprint);
  
  const Icon = Icons.leaf;

  return (
    <div className="space-y-6">
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Monthly Footprint</CardTitle>
            <Icons.footprint className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {formatCarbonFootprint(monthlyFootprint)}
            </div>
            <p className="text-xs text-muted-foreground">
              {isOverBudget ? (
                <span className="text-destructive">
                  {formatCarbonFootprint(monthlyFootprint - monthlyBudget)} over budget
                </span>
              ) : (
                <span className="text-green-600">
                  {formatCarbonFootprint(remainingBudget)} remaining
                </span>
              )}
            </p>
          </CardContent>
        </Card>
        
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Vs. Average</CardTitle>
            <Icons.trendingDown className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {Math.round((1 - monthlyFootprint / comparison.average) * 100)}%
            </div>
            <p className="text-xs text-muted-foreground">
              lower than average user
            </p>
          </CardContent>
        </Card>
        
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Top Category</CardTitle>
            <Icons.pieChart className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold capitalize">
              {topCategories[0]?.name || 'N/A'}
            </div>
            <p className="text-xs text-muted-foreground">
              {topCategories[0]?.percentage.toFixed(0)}% of total
            </p>
          </CardContent>
        </Card>
        
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Eco Score</CardTitle>
            <Icons.star className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {Math.round(100 - (monthlyFootprint / comparison.bestInClass) * 100)}/100
            </div>
            <p className="text-xs text-muted-foreground">
              {monthlyFootprint <= comparison.bestInClass * 1.1 ? (
                <span className="text-green-600">Excellent! 🎉</span>
              ) : monthlyFootprint <= comparison.bestInClass * 1.5 ? (
                <span className="text-amber-600">Good, can improve</span>
              ) : (
                <span className="text-destructive">Needs work</span>
              )}
            </p>
          </CardContent>
        </Card>
      </div>
      
      <Card>
        <CardHeader>
          <CardTitle>Monthly Carbon Budget</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-2">
            <div className="flex justify-between text-sm">
              <span>0 kg</span>
              <span>{formatCarbonFootprint(monthlyBudget)}</span>
              <span>{formatCarbonFootprint(monthlyBudget * 1.5)}</span>
            </div>
            <Progress 
              value={progress} 
              className={`h-3 ${isOverBudget ? 'bg-destructive/20' : 'bg-green-100'}`}
              indicatorClassName={isOverBudget ? 'bg-destructive' : 'bg-green-500'}
            />
            <div className="flex justify-between text-sm text-muted-foreground">
              <span>Current: {formatCarbonFootprint(monthlyFootprint)}</span>
              <span>Goal: {formatCarbonFootprint(monthlyBudget)}</span>
            </div>
          </div>
        </CardContent>
      </Card>
      
      <div className="grid gap-4 md:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>Top Impact Categories</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {topCategories.map((category) => (
                <div key={category.name} className="space-y-1">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-2">
                      <span className="font-medium capitalize">{category.name}</span>
                      <Badge variant="outline" className="text-xs">
                        {category.percentage}%
                      </Badge>
                    </div>
                    <span className="text-sm text-muted-foreground">
                      {formatCarbonFootprint(category.amount)}
                    </span>
                  </div>
                  <Progress 
                    value={category.percentage} 
                    className="h-2 bg-gray-100"
                    indicatorClassName="bg-amber-500"
                  />
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
        
        <Card>
          <CardHeader>
            <div className="flex items-center justify-between">
              <CardTitle>Personalized Recommendations</CardTitle>
              <Button variant="ghost" size="sm" className="h-8">
                View All
              </Button>
            </div>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {recommendations.map((rec) => {
                const Icon = Icons[rec.icon] || Icons.lightbulb;
                return (
                  <div key={rec.id} className="flex items-start space-x-4">
                    <div className="rounded-full bg-primary/10 p-2">
                      <Icon className="h-4 w-4 text-primary" />
                    </div>
                    <div className="flex-1">
                      <h4 className="font-medium">{rec.title}</h4>
                      <p className="text-sm text-muted-foreground">
                        {rec.impact}
                      </p>
                      <Button variant="link" size="sm" className="h-6 p-0 text-sm">
                        {rec.action} →
                      </Button>
                    </div>
                  </div>
                );
              })}
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
