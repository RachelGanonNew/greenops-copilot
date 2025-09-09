'use client';

import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Icons } from '@/components/icons';

type Tip = {
  id: string;
  title: string;
  description: string;
  category: string;
  impact: 'low' | 'medium' | 'high';
};

const tips: Tip[] = [
  {
    id: '1',
    title: 'Switch to LED Bulbs',
    description: 'Replace incandescent bulbs with LED lights to save up to 80% on lighting costs.',
    category: 'Energy',
    impact: 'medium',
  },
  {
    id: '2',
    title: 'Use Reusable Bags',
    description: 'Bring your own bags when shopping to reduce plastic waste.',
    category: 'Waste',
    impact: 'high',
  },
  {
    id: '3',
    title: 'Meal Planning',
    description: 'Plan meals to reduce food waste and save money on groceries.',
    category: 'Food',
    impact: 'high',
  },
  {
    id: '4',
    title: 'Public Transport',
    description: 'Use public transportation or carpool to reduce your carbon footprint.',
    category: 'Transport',
    impact: 'high',
  },
];

const ImpactBadge = ({ impact }: { impact: string }) => {
  const impactStyles = {
    low: 'bg-green-100 text-green-800',
    medium: 'bg-yellow-100 text-yellow-800',
    high: 'bg-red-100 text-red-800',
  };

  return (
    <span className={`text-xs px-2 py-1 rounded-full ${impactStyles[impact as keyof typeof impactStyles]}`}>
      {impact} impact
    </span>
  );
};

export function SustainabilityTips() {
  return (
    <Card>
      <CardHeader className="pb-3">
        <div className="flex items-center justify-between">
          <CardTitle>Sustainability Tips</CardTitle>
          <Button variant="ghost" size="sm">
            View All
          </Button>
        </div>
      </CardHeader>
      <CardContent className="space-y-4">
        {tips.map((tip) => (
          <div key={tip.id} className="flex items-start space-x-4">
            <div className="rounded-full bg-green-100 p-2">
              <Icons.lightbulb className="h-5 w-5 text-green-600" />
            </div>
            <div className="flex-1">
              <div className="flex items-center justify-between">
                <h4 className="font-medium">{tip.title}</h4>
                <ImpactBadge impact={tip.impact} />
              </div>
              <p className="text-sm text-muted-foreground mt-1">{tip.description}</p>
              <div className="mt-2 flex items-center text-xs text-muted-foreground">
                <Icons.tag className="h-3 w-3 mr-1" />
                {tip.category}
              </div>
            </div>
          </div>
        ))}
      </CardContent>
    </Card>
  );
}
