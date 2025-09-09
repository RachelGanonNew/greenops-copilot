'use client';

import { useEffect, useState } from 'react';
import { useSession } from 'next-auth/react';
import { useRouter } from 'next/navigation';

// Components
import { 
  Card, 
  CardContent, 
  CardDescription, 
  CardHeader, 
  CardTitle,
  CardFooter
} from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Progress } from '@/components/ui/progress';
import { Badge } from '@/components/ui/badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Icons } from '@/components/icons';
import { TransactionsTable } from '@/components/transactions-table';
import { Overview } from '@/components/overview';
import { AIAssistant } from '@/components/ai-assistant';

// Utils
import { formatCurrency } from '@/lib/utils';

// Import recharts components
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend
} from 'recharts';

// Types
import { 
  CarbonFootprint, 
  Transaction, 
  SavingsOpportunity,
  User,
  AgentAction,
  AISummary
} from '@/types';

// Session type is now defined in types/index.ts

// Constants
const DEFAULT_PAGE_SIZE = 10;

// Helper Functions
const getDifficultyBadgeVariant = (difficulty: string) => {
  switch (difficulty.toLowerCase()) {
    case 'easy':
      return 'default';
    case 'medium':
      return 'secondary';
    case 'hard':
      return 'destructive';
    default:
      return 'outline';
  }
};

// Mock data - replace with real API calls
const MOCK_TRANSACTIONS: Transaction[] = [
  { 
    id: '1', 
    user_id: 'user_1',
    amount: 45.99, 
    merchant: 'Whole Foods', 
    category: 'groceries', 
    date: '2023-06-15',
    created_at: '2023-06-15T10:00:00Z',
    updated_at: '2023-06-15T10:00:00Z'
  },
  { 
    id: '2',
    user_id: 'user_1',
    amount: 120.50, 
    merchant: 'Amazon', 
    category: 'shopping', 
    date: '2023-06-14',
    created_at: '2023-06-14T10:00:00Z',
    updated_at: '2023-06-14T10:00:00Z',
    carbon_impact_kg: 8.7 
  },
  { 
    id: '3',
    user_id: 'user_1',
    amount: 15.75, 
    merchant: 'Starbucks', 
    category: 'dining', 
    date: '2023-06-14',
    created_at: '2023-06-14T10:00:00Z',
    updated_at: '2023-06-14T10:00:00Z',
    carbon_impact_kg: 1.2 
  },
  { 
    id: '4',
    user_id: 'user_1',
    amount: 68.40, 
    merchant: 'Shell', 
    category: 'transportation', 
    date: '2023-06-13',
    created_at: '2023-06-13T10:00:00Z',
    updated_at: '2023-06-13T10:00:00Z',
    carbon_impact_kg: 24.8 
  },
  { 
    id: '5',
    user_id: 'user_1',
    amount: 89.99, 
    merchant: 'Patagonia', 
    category: 'shopping', 
    date: '2023-06-12',
    created_at: '2023-06-12T10:00:00Z',
    updated_at: '2023-06-12T10:00:00Z',
    carbon_impact_kg: 3.2 
  },
];

const MOCK_CARBON_FOOTPRINT: CarbonFootprint = {
  id: 'cf1',
  user_id: 'user1',
  date: '2023-06-15',
  total_kg: 345.67,
  by_category: {
    shopping: 125.4,
    transportation: 156.8,
    dining: 42.3,
    groceries: 21.17
  },
  highest_impact_category: 'transportation',
  reduction_tips: [
    'Consider using public transportation more often',
    'Try carpooling to reduce emissions'
  ],
  savings_opportunities: [
    {
      category: 'transportation',
      title: 'Use public transport',
      description: 'Save up to 50% on transportation emissions',
      potential_savings_kg: 15.5,
      difficulty: 'medium',
      category_spend: 156.8
    }
  ]
};

const MOCK_SAVINGS_OPPORTUNITIES: SavingsOpportunity[] = [
  {
    category: 'food',
    title: 'Reduce meat consumption',
    description: 'Save up to 0.5kg CO2 per meal',
    difficulty: 'easy',
    potential_savings_kg: 10,
    category_spend: 200
  },
  {
    category: 'transportation',
    title: 'Use public transport',
    description: 'Reduce emissions by 50-75% vs driving',
    difficulty: 'medium',
    potential_savings_kg: 20,
    category_spend: 150
  },
  {
    category: 'energy',
    title: 'Switch to a green energy provider',
    description: 'Save up to 1.5 tons of CO2/year',
    difficulty: 'hard',
    potential_savings_kg: 30,
    category_spend: 100
  }
];

export default function DashboardPage() {
  // Get user session
  const { data: session, status } = useSession();
  const router = useRouter();
  
  // State management
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [activeTab, setActiveTab] = useState('overview');
  
  const handleTabChange = (value: string) => {
    if (['overview', 'transactions', 'goals', 'insights'].includes(value)) {
      setActiveTab(value as 'overview' | 'transactions' | 'goals' | 'insights');
    }
  };
  const [recentTransactions, setRecentTransactions] = useState<Transaction[]>([]);
  const [carbonFootprint, setCarbonFootprint] = useState<CarbonFootprint | null>(null);
  const [savingsOpportunities, setSavingsOpportunities] = useState<SavingsOpportunity[]>([]);
  const [monthlySpending, setMonthlySpending] = useState<number>(0);
  const [savingsPercentage, setSavingsPercentage] = useState<number>(0);
  
  // Derived state
  const isAuthenticated = status === 'authenticated';
  const isSessionLoading = status === 'loading';

  // Handle authentication redirect
  useEffect(() => {
    if (!isSessionLoading && !isAuthenticated) {
      router.push('/auth/sign-in');
    }
  }, [isAuthenticated, isSessionLoading, router]);

  // Calculate monthly spending from transactions
  const calculateMonthlySpending = (transactions: Transaction[]): number => {
    return transactions.reduce((sum, tx) => sum + tx.amount, 0);
  };

  // Calculate total carbon impact across all transactions
  const totalCarbonImpact = (transactions: Transaction[]): number => {
    return transactions.reduce(
      (sum, transaction) => sum + ((transaction as any).carbon_impact_kg || 0),
      0
    );
  };

  // Calculate savings percentage based on carbon footprint
  const calculateSavingsPercentage = (currentKg: number): number => {
    const targetKg = 150; // target kg CO2e/month
    return Math.max(0, Math.round(((targetKg - currentKg) / targetKg) * 100));
  };

  // Fetch data from API
  const fetchData = async (): Promise<void> => {
    if (!isAuthenticated || !session?.user?.email) return;
    
    try {
      setIsLoading(true);
      
      // Fetch transactions and carbon footprint in parallel
      const [transactionsRes, footprintRes, opportunitiesRes] = await Promise.all([
        fetch(`/api/transactions?user_email=${encodeURIComponent(session.user.email)}`),
        fetch(`/api/carbon/footprint?user_email=${encodeURIComponent(session.user.email)}`),
        fetch(`/api/savings-opportunities?user_email=${encodeURIComponent(session.user.email)}`)
      ]);
      
      if (!transactionsRes.ok || !footprintRes.ok || !opportunitiesRes.ok) {
        throw new Error('Failed to fetch data');
      }
      
      const transactions = await transactionsRes.json();
      const footprint = await footprintRes.json();
      const opportunities = await opportunitiesRes.json();
      
      setRecentTransactions(transactions);
      setCarbonFootprint(footprint);
      setSavingsOpportunities(opportunities);
      setMonthlySpending(calculateMonthlySpending(transactions));
      
      // Calculate savings percentage if we have footprint data
      if (footprint) {
        setSavingsPercentage(calculateSavingsPercentage(footprint.total_kg));
      }
    } catch (error) {
      console.error('Error fetching data:', error);
      // Fallback to mock data in case of error
      setRecentTransactions(MOCK_TRANSACTIONS);
      setCarbonFootprint(MOCK_CARBON_FOOTPRINT);
      setSavingsOpportunities(MOCK_SAVINGS_OPPORTUNITIES);
      setMonthlySpending(calculateMonthlySpending(MOCK_TRANSACTIONS));
      setSavingsPercentage(calculateSavingsPercentage(MOCK_CARBON_FOOTPRINT.total_kg));
    } finally {
      setIsLoading(false);
    }
  };
  
  // Initial data load
  useEffect(() => {
    if (isAuthenticated) {
      fetchData();
    }
  }, [isAuthenticated]);

  // Using getDifficultyBadgeVariant for badge variants

  // Render loading state
  if (isLoading || isSessionLoading) {
    return (
      <div className="flex items-center justify-center h-screen">
        <Icons.spinner className="h-8 w-8 animate-spin" />
      </div>
    );
  }

  return (
    <div className="flex-1 space-y-6 p-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Welcome back, {session?.user?.name || 'User'}</h1>
          <p className="text-muted-foreground">Here's your sustainability dashboard</p>
        </div>
        <div className="flex items-center space-x-2">
          <Button variant="outline">
            <Icons.download className="mr-2 h-4 w-4" />
            Export Data
          </Button>
        </div>
      </div>
      
      {/* AI Assistant Section */}
      <AIAssistant userId={session?.user?.id || ''} />
      
      <Tabs 
        defaultValue="overview" 
        onValueChange={handleTabChange} 
        className="space-y-4"
      >
        <TabsList>
          <TabsTrigger value="overview">Overview</TabsTrigger>
          <TabsTrigger value="transactions">Transactions</TabsTrigger>
          <TabsTrigger value="goals">Goals</TabsTrigger>
          <TabsTrigger value="insights">Insights</TabsTrigger>
        </TabsList>
        
        <TabsContent value="overview" className="space-y-4">
          
          <div className="grid gap-4 md:grid-cols-3 mt-6">
            <Card>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">Carbon Footprint</CardTitle>
                <Icons.footprint className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">{carbonFootprint?.total_kg.toFixed(1)} kg CO₂</div>
                <p className="text-xs text-muted-foreground">
                  {savingsPercentage > 0 ? `${savingsPercentage}% better than average` : 'Track more to see your impact'}
                </p>
              </CardContent>
            </Card>
            <Card>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">Monthly Spending</CardTitle>
                <Icons.dollar className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">${monthlySpending.toFixed(2)}</div>
                <p className="text-xs text-muted-foreground">
                  {monthlySpending > 0 ? `${((monthlySpending / 1000) * 100).toFixed(0)}% of budget` : 'No budget set'}
                </p>
              </CardContent>
            </Card>
            <Card>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">Top Category</CardTitle>
                <Icons.barChart className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">
                  {carbonFootprint?.by_category && 
                    Object.keys(carbonFootprint.by_category).length > 0 &&
                    (() => {
                      const categories = Object.keys(carbonFootprint.by_category);
                      return categories.length > 0 
                        ? categories.reduce((a, b) => 
                            Number(carbonFootprint.by_category[a]) > Number(carbonFootprint.by_category[b]) ? a : b
                          )
                        : '';
                    })()}
                </div>
                <p className="text-xs text-muted-foreground">
                  {(() => {
                    if (!carbonFootprint?.by_category || Object.keys(carbonFootprint.by_category).length === 0) {
                      return '0 kg CO₂';
                    }
                    
                    const categories = Object.entries(carbonFootprint.by_category);
                    if (categories.length === 0) return '0 kg CO₂';
                    
                    const maxEntry = categories.reduce((max, [key, value]) => {
                      const numValue = Number(value);
                      return numValue > Number(max[1]) ? [key, value] : max;
                    }, categories[0]);
                    
                    return `${maxEntry[1]} kg CO₂`;
                  })()}
                </p>
              </CardContent>
            </Card>
          </div>
          
          <div className="grid gap-4 md:grid-cols-2">
            <Card>
              <CardHeader>
                <CardTitle>Monthly Carbon Trend</CardTitle>
              </CardHeader>
              <CardContent className="h-[400px]">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart
                    data={[
                      { name: 'Jan', value: 280 },
                      { name: 'Feb', value: 265 },
                      { name: 'Mar', value: 250 },
                      { name: 'Apr', value: 240 },
                      { name: 'May', value: 230 },
                      { name: 'Jun', value: carbonFootprint?.total_kg || 220 },
                    ]}
                    margin={{ top: 5, right: 20, left: 0, bottom: 5 }}
                  >
                    <CartesianGrid strokeDasharray="3 3" opacity={0.2} vertical={false} />
                    <XAxis 
                      dataKey="name"
                      axisLine={false}
                      tickLine={false}
                      tick={{ fill: '#6b7280' }}
                    />
                    <YAxis 
                      axisLine={false}
                      tickLine={false}
                      tick={{ fill: '#6b7280' }}
                      tickFormatter={(value: number) => `${value} kg`}
                    />
                    <Tooltip 
                      formatter={(value: number) => [`${value.toFixed(2)} kg CO₂`, 'Carbon Footprint']}
                      labelFormatter={(label: string) => `Month: ${label}`}
                    />
                    <Legend />
                    <Line 
                      type="monotone"
                      dataKey="value"
                      name="Carbon Footprint"
                      stroke="#22c55e"
                      strokeWidth={2}
                      dot={{ r: 4 }}
                      activeDot={{ r: 6, stroke: '#16a34a', strokeWidth: 2 }}
                    />
                  </LineChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>
            
            <Card>
              <CardHeader>
                <div className="flex items-center justify-between">
                  <CardTitle>Recent Transactions</CardTitle>
                  <Button variant="ghost" size="sm" className="h-8">
                    View All
                  </Button>
                </div>
              </CardHeader>
              <CardContent>
                <div className="space-y-6">
                  {recentTransactions.slice(0, 5).map((transaction) => (
                    <div key={transaction.id} className="flex items-center justify-between">
                      <div className="flex items-center space-x-3">
                        <div className="rounded-lg bg-muted p-2">
                          <Icons.products className="h-5 w-5 text-muted-foreground" />
                        </div>
                        <div>
                          <p className="font-medium">{transaction.merchant}</p>
                          <p className="text-sm text-muted-foreground capitalize">{transaction.category}</p>
                        </div>
                      </div>
                      <div className="text-right">
                        <p className="font-medium">{formatCurrency(transaction.amount)}</p>
                        <div className="flex items-center justify-end space-x-1">
                          <Icons.footprint className="h-3 w-3 text-amber-600" />
                          <span className="text-xs text-muted-foreground">
                            {transaction.carbon_impact_kg}
                          </span>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </div>
        </TabsContent>
        
        <TabsContent value="transactions">
          <Card>
            <CardHeader>
              <CardTitle>Transaction History</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="rounded-md border">
                <div className="relative w-full overflow-auto">
                  <table className="w-full caption-bottom text-sm">
                    <thead className="[&_tr]:border-b">
                      <tr className="border-b transition-colors hover:bg-muted/50 data-[state=selected]:bg-muted">
                        <th className="h-12 px-4 text-left align-middle font-medium text-muted-foreground">Date</th>
                        <th className="h-12 px-4 text-left align-middle font-medium text-muted-foreground">Merchant</th>
                        <th className="h-12 px-4 text-left align-middle font-medium text-muted-foreground">Category</th>
                        <th className="h-12 px-4 text-right align-middle font-medium text-muted-foreground">Amount</th>
                        <th className="h-12 px-4 text-right align-middle font-medium text-muted-foreground">Carbon Impact</th>
                      </tr>
                    </thead>
                    <tbody className="[&_tr:last-child]:border-0">
                      {recentTransactions.map((transaction) => (
                        <tr key={transaction.id} className="border-b transition-colors hover:bg-muted/50">
                          <td className="p-4 align-middle">
                            {new Date(transaction.date).toLocaleDateString()}
                          </td>
                          <td className="p-4 align-middle font-medium">
                            {transaction.merchant}
                          </td>
                          <td className="p-4 align-middle">
                            <Badge variant="outline" className="capitalize">
                              {transaction.category}
                            </Badge>
                          </td>
                          <td className="p-4 text-right align-middle font-medium">
                            {formatCurrency(transaction.amount)}
                          </td>
                          <td className="p-4 text-right align-middle">
                            <div className="flex items-center justify-end space-x-2">
                              <Icons.insights className="h-4 w-4 mr-2" />
                              <span>{transaction.carbon_impact_kg}</span>
                            </div>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            </CardContent>
          </Card>
        </TabsContent>
        
        <TabsContent value="goals">
          <Card>
            <CardHeader>
              <CardTitle>Sustainability Goals</CardTitle>
              <p className="text-sm text-muted-foreground">
                Track your progress towards a more sustainable lifestyle
              </p>
            </CardHeader>
            <CardContent>
              <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
                <Card className="col-span-4">
                  <CardHeader>
                    <div className="flex items-center justify-between">
                      <CardTitle>Carbon Impact</CardTitle>
                      <Icons.footprint className="h-5 w-5 text-green-500" />
                    </div>
                    <CardDescription>
                      Your total carbon impact this month
                    </CardDescription>
                  </CardHeader>
                  <CardContent>
                    <div className="text-3xl font-bold">
                      {carbonFootprint?.total_kg.toFixed(2)} kg CO₂e
                    </div>
                    <div className="mt-4">
                      <div className="flex justify-between text-sm text-muted-foreground mb-1">
                        <span>Your impact</span>
                        <span>{savingsPercentage}% below average</span>
                      </div>
                      <Progress value={100 - savingsPercentage} className="h-2" />
                    </div>
                    
                    {carbonFootprint?.highest_impact_category && (
                      <div className="mt-4 p-3 bg-muted/50 rounded-lg">
                        <h4 className="font-medium mb-2">
                          Your highest impact category: 
                          <span className="capitalize">
                            {' '}{carbonFootprint.highest_impact_category.replace('_', ' ')}
                          </span>
                        </h4>
                        {carbonFootprint.reduction_tips && carbonFootprint.reduction_tips.length > 0 && (
                          <ul className="text-sm space-y-1 mt-2">
                            {(carbonFootprint.reduction_tips || []).slice(0, 2).map((tip, i) => (
                              <li key={i} className="flex items-start">
                                <Icons.checkCircle className="h-4 w-4 text-green-500 mt-0.5 mr-2 flex-shrink-0" />
                                <span>{tip}</span>
                              </li>
                            ))}
                          </ul>
                        )}
                      </div>
                    )}
                  </CardContent>
                </Card>
                
                <Card>
                  <CardHeader>
                    <div className="flex items-center justify-between">
                      <CardTitle>Savings Opportunities</CardTitle>
                      <Icons.piggyBank className="h-5 w-5 text-green-500" />
                    </div>
                    <CardDescription>
                      Reduce your carbon footprint with these actions
                    </CardDescription>
                  </CardHeader>
                  <CardContent className="space-y-4">
                    {savingsOpportunities.length > 0 ? (
                      savingsOpportunities.slice(0, 3).map((opportunity, i) => (
                        <div key={i} className="p-3 bg-muted/30 rounded-lg border">
                          <div className="flex justify-between items-start">
                            <div>
                              <h4 className="font-medium">{opportunity.title}</h4>
                              <p className="text-sm text-muted-foreground mt-1">
                                {opportunity.description}
                              </p>
                              <div className="flex items-center mt-2">
                                <Badge 
                                  variant={getDifficultyBadgeVariant(opportunity.difficulty)}
                                  className="text-xs"
                                >
                                  {opportunity.difficulty.charAt(0).toUpperCase() + opportunity.difficulty.slice(1)}
                                </Badge>
                                <span className="ml-2 text-sm font-medium">
                                  Save up to {opportunity.potential_savings_kg} kg CO₂e
                                </span>
                              </div>
                            </div>
                            <Button variant="outline" size="sm" className="ml-2">
                              View
                            </Button>
                          </div>
                        </div>
                      ))
                    ) : (
                      <div className="text-center py-6 text-muted-foreground">
                        <Icons.checkCircle2 className="h-8 w-8 mx-auto mb-2 opacity-50" />
                        <p>Great job! No additional savings opportunities found.</p>
                        <p className="text-sm mt-1">Keep up the good work!</p>
                      </div>
                    )}
                  </CardContent>
                  {savingsOpportunities.length > 3 && (
                    <CardFooter className="border-t pt-4">
                      <Button variant="ghost" className="w-full">
                        View all opportunities ({savingsOpportunities.length})
                      </Button>
                    </CardFooter>
                  )}
                </Card>
              </div>
            </CardContent>
          </Card>
        </TabsContent>
        
        <TabsContent value="insights">
          <Card>
            <CardHeader>
              <CardTitle>Sustainability Insights</CardTitle>
              <p className="text-sm text-muted-foreground">
                Personalized recommendations to reduce your environmental impact
              </p>
            </CardHeader>
            <CardContent>
              <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
                {[
                  {
                    title: 'Energy Usage',
                    icon: 'zap',
                    description: 'Your energy usage is 15% higher than similar households in your area.',
                    action: 'View energy saving tips',
                    color: 'bg-amber-100 text-amber-800',
                    iconColor: 'text-amber-600'
                  },
                  {
                    title: 'Transportation',
                    icon: 'car',
                    description: 'Consider carpooling or public transport to reduce your carbon footprint.',
                    action: 'Find carpool options',
                    color: 'bg-blue-100 text-blue-800',
                    iconColor: 'text-blue-600'
                  },
                  {
                    title: 'Food Choices',
                    icon: 'utensils',
                    description: 'Try meatless Mondays to reduce your dietary carbon footprint by up to 20%.',
                    action: 'View recipes',
                    color: 'bg-green-100 text-green-800',
                    iconColor: 'text-green-600'
                  },
                  {
                    title: 'Waste Reduction',
                    icon: 'trash2',
                    description: 'You could save 30% on waste by composting food scraps.',
                    action: 'Learn about composting',
                    color: 'bg-emerald-100 text-emerald-800',
                    iconColor: 'text-emerald-600'
                  },
                  {
                    title: 'Water Usage',
                    icon: 'droplet',
                    description: 'Your water usage is 10% higher than the average in your region.',
                    action: 'View conservation tips',
                    color: 'bg-cyan-100 text-cyan-800',
                    iconColor: 'text-cyan-600'
                  },
                  {
                    title: 'Shopping Habits',
                    icon: 'shopping-bag',
                    description: '80% of your purchases are from sustainable brands. Great job!',
                    action: 'Discover more brands',
                    color: 'bg-purple-100 text-purple-800',
                    iconColor: 'text-purple-600'
                  }
                ].map((insight, i) => {
                  const Icon = Icons[insight.icon as keyof typeof Icons] || Icons.insights;
                  return (
                    <Card key={i} className="overflow-hidden">
                      <div className={`p-4 ${insight.color}`}>
                        <div className="flex items-center justify-between">
                          <h3 className="font-semibold">{insight.title}</h3>
                          <div className={`rounded-full p-2 ${insight.color.replace('text-', 'bg-').replace('800', '200')}`}>
                            <Icon className={`h-5 w-5 ${insight.iconColor}`} />
                          </div>
                        </div>
                      </div>
                      <CardContent className="p-4">
                        <p className="mb-4 text-sm text-muted-foreground">
                          {insight.description}
                        </p>
                        <Button variant="outline" size="sm" className="w-full">
                          {insight.action}
                        </Button>
                      </CardContent>
                    </Card>
                  );
                })}
              </div>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  );
}
