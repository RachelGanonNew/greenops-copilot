'use client';

import { useState, useEffect } from 'react';
import { useSession } from '@descope/nextjs-sdk/client';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import { format } from 'date-fns';
import { Plus, Search, Upload, Receipt } from 'lucide-react';

import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table';
import { Badge } from '@/components/ui/badge';
import { Icons } from '@/components/icons';
import { formatCurrency, formatCarbonFootprint } from '@/lib/utils';

type Transaction = {
  id: string;
  amount: number;
  currency: string;
  merchant: string;
  category: string;
  date: string;
  carbon_impact_kg: number;
  is_sustainable?: boolean;
  status?: 'pending' | 'completed' | 'cancelled';
};

const CATEGORY_ICONS: Record<string, keyof typeof Icons> = {
  groceries: 'shoppingCart',
  shopping: 'shoppingBag',
  transport: 'car',
  dining: 'utensils',
  entertainment: 'film',
  bills: 'fileText',
  other: 'dollarSign',
};

const STATUS_COLORS = {
  pending: 'bg-yellow-100 text-yellow-800',
  completed: 'bg-green-100 text-green-800',
  cancelled: 'bg-red-100 text-red-800',
};

// Mock data - replace with API calls in production
const mockTransactions: Transaction[] = [
  {
    id: '1',
    amount: 45.67,
    currency: 'USD',
    merchant: 'Whole Foods',
    category: 'groceries',
    date: '2023-07-15',
    carbon_impact_kg: 2.3,
    is_sustainable: true,
    status: 'completed',
  },
  {
    id: '2',
    amount: 89.99,
    currency: 'USD',
    merchant: 'Amazon',
    category: 'shopping',
    date: '2023-07-14',
    carbon_impact_kg: 5.1,
    status: 'completed',
  },
  {
    id: '3',
    amount: 12.50,
    currency: 'USD',
    merchant: 'Local Coffee Shop',
    category: 'dining',
    date: '2023-07-14',
    carbon_impact_kg: 0.8,
    is_sustainable: true,
    status: 'completed',
  },
  {
    id: '4',
    amount: 35.20,
    currency: 'USD',
    merchant: 'Uber',
    category: 'transport',
    date: '2023-07-13',
    carbon_impact_kg: 3.4,
    status: 'completed',
  },
  {
    id: '5',
    amount: 120.00,
    currency: 'USD',
    merchant: 'Electric Company',
    category: 'bills',
    date: '2023-07-10',
    carbon_impact_kg: 15.2,
    status: 'pending',
  },
];

export default function TransactionsPage() {
  const { isAuthenticated, isSessionLoading } = useSession();
  const router = useRouter();
  const [transactions, setTransactions] = useState<Transaction[]>([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [isLoading, setIsLoading] = useState(true);
  const [activeTab, setActiveTab] = useState('all');
  const [dateRange, setDateRange] = useState('30days');

  useEffect(() => {
    if (!isSessionLoading && !isAuthenticated) {
      router.push('/auth/sign-in');
      return;
    }

    if (isAuthenticated) {
      // Simulate API call
      const timer = setTimeout(() => {
        setTransactions(mockTransactions);
        setIsLoading(false);
      }, 500);

      return () => clearTimeout(timer);
    }
  }, [isAuthenticated, isSessionLoading, router]);

  const filteredTransactions = transactions.filter((transaction) => {
    const matchesSearch = transaction.merchant.toLowerCase().includes(searchQuery.toLowerCase()) ||
      transaction.category.toLowerCase().includes(searchQuery.toLowerCase());
    
    if (activeTab === 'all') return matchesSearch;
    if (activeTab === 'sustainable') return matchesSearch && transaction.is_sustainable;
    if (activeTab === 'pending') return matchesSearch && transaction.status === 'pending';
    
    return matchesSearch && transaction.status === activeTab;
  });

  const getCategoryIcon = (category: string) => {
    const iconKey = CATEGORY_ICONS[category.toLowerCase()] || 'dollarSign';
    const Icon = Icons[iconKey];
    return <Icon className="h-4 w-4 text-muted-foreground" />;
  };

  if (isSessionLoading || isLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <Icons.spinner className="h-8 w-8 animate-spin" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col justify-between space-y-4 md:flex-row md:items-center md:space-y-0">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Transactions</h1>
          <p className="text-muted-foreground">
            View and manage your transaction history
          </p>
        </div>
        <div className="flex space-x-2">
          <Button asChild>
            <Link href="/transactions/add">
              <Plus className="mr-2 h-4 w-4" />
              Add Transaction
            </Link>
          </Button>
          <Button variant="outline">
            <Upload className="mr-2 h-4 w-4" />
            Import
          </Button>
        </div>
      </div>

      <Card>
        <CardHeader className="space-y-4 sm:space-y-0 sm:flex-row sm:items-center sm:justify-between">
          <div className="relative w-full sm:max-w-sm">
            <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
            <Input
              placeholder="Search transactions..."
              className="pl-9"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
            />
          </div>
          <div className="flex items-center space-x-2">
            <select
              value={dateRange}
              onChange={(e) => setDateRange(e.target.value)}
              className="rounded-md border p-2 text-sm"
            >
              <option value="7days">Last 7 days</option>
              <option value="30days">Last 30 days</option>
              <option value="90days">Last 90 days</option>
              <option value="year">This year</option>
              <option value="all">All time</option>
            </select>
          </div>
        </CardHeader>

        <Tabs value={activeTab} onValueChange={setActiveTab} className="px-6">
          <TabsList>
            <TabsTrigger value="all">All</TabsTrigger>
            <TabsTrigger value="sustainable">Sustainable</TabsTrigger>
            <TabsTrigger value="completed">Completed</TabsTrigger>
            <TabsTrigger value="pending">Pending</TabsTrigger>
          </TabsList>
        </Tabs>

        <CardContent className="pt-6">
          {filteredTransactions.length === 0 ? (
            <div className="flex flex-col items-center justify-center py-12 text-center">
              <Receipt className="h-12 w-12 text-muted-foreground mb-4" />
              <h3 className="text-lg font-medium">No transactions found</h3>
              <p className="text-sm text-muted-foreground">
                {searchQuery ? 'Try a different search term' : 'Get started by adding a new transaction'}
              </p>
              {!searchQuery && (
                <Button className="mt-4">
                  <Plus className="mr-2 h-4 w-4" />
                  Add Transaction
                </Button>
              )}
            </div>
          ) : (
            <div className="rounded-md border">
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Merchant</TableHead>
                    <TableHead>Category</TableHead>
                    <TableHead>Date</TableHead>
                    <TableHead className="text-right">Amount</TableHead>
                    <TableHead className="text-right">Carbon Impact</TableHead>
                    <TableHead>Status</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {filteredTransactions.map((transaction) => (
                    <TableRow key={transaction.id}>
                      <TableCell className="font-medium">
                        <div className="flex items-center space-x-2">
                          {transaction.is_sustainable && (
                            <Icons.leaf className="h-4 w-4 text-green-500" />
                          )}
                          <span>{transaction.merchant}</span>
                        </div>
                      </TableCell>
                      <TableCell>
                        <div className="flex items-center space-x-2">
                          {getCategoryIcon(transaction.category)}
                          <span className="capitalize">{transaction.category}</span>
                        </div>
                      </TableCell>
                      <TableCell>
                        {format(new Date(transaction.date), 'MMM d, yyyy')}
                      </TableCell>
                      <TableCell className="text-right font-medium">
                        {formatCurrency(transaction.amount, transaction.currency)}
                      </TableCell>
                      <TableCell className="text-right">
                        {formatCarbonFootprint(transaction.carbon_impact_kg)}
                      </TableCell>
                      <TableCell>
                        {transaction.status && (
                          <Badge className={STATUS_COLORS[transaction.status]}>
                            {transaction.status.charAt(0).toUpperCase() + transaction.status.slice(1)}
                          </Badge>
                        )}
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
