'use client';

import { format } from 'date-fns';
import { MoreHorizontal } from 'lucide-react';

import { Button } from '@/components/ui/button';
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from '@/components/ui/card';
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu';
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table';
import { Badge } from '@/components/ui/badge';
import { Icons } from '@/components/icons';
import { formatCurrency, formatCarbonFootprint, getCategoryColor } from '@/lib/utils';

type Transaction = {
  id: string;
  amount: number;
  currency: string;
  merchant: string;
  category: string;
  date: string;
  carbon_impact_kg: number;
  is_sustainable?: boolean;
};

interface RecentTransactionsProps {
  transactions: Transaction[];
  onViewAll?: () => void;
}

const CATEGORY_ICONS: Record<string, keyof typeof Icons> = {
  groceries: 'shoppingCart',
  shopping: 'shoppingBag',
  transport: 'car',
  dining: 'utensils',
  entertainment: 'film',
  bills: 'fileText',
  other: 'dollarSign',};

export function RecentTransactions({ transactions, onViewAll }: RecentTransactionsProps) {
  const getCategoryIcon = (category: string) => {
    const iconKey = CATEGORY_ICONS[category.toLowerCase()] || 'dollarSign';
    const Icon = Icons[iconKey];
    return <Icon className="h-4 w-4 text-muted-foreground" />;
  };

  if (transactions.length === 0) {
    return (
      <Card className="col-span-3">
        <CardHeader>
          <CardTitle>Recent Transactions</CardTitle>
          <CardDescription>No transactions found.</CardDescription>
        </CardHeader>
      </Card>
    );
  }

  return (
    <Card className="col-span-3">
      <CardHeader className="flex flex-row items-center justify-between">
        <div className="space-y-1">
          <CardTitle>Recent Transactions</CardTitle>
          <CardDescription>Your most recent transactions</CardDescription>
        </div>
        {onViewAll && (
          <Button variant="outline" size="sm" onClick={onViewAll}>
            View All
          </Button>
        )}
      </CardHeader>
      <CardContent>
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Merchant</TableHead>
              <TableHead>Category</TableHead>
              <TableHead>Date</TableHead>
              <TableHead className="text-right">Amount</TableHead>
              <TableHead className="text-right">Carbon Impact</TableHead>
              <TableHead className="w-[50px]"></TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {transactions.map((transaction) => (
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
                  <Badge variant="outline" className={getCategoryColor(transaction.category)}>
                    {formatCarbonFootprint(transaction.carbon_impact_kg)}
                  </Badge>
                </TableCell>
                <TableCell>
                  <DropdownMenu>
                    <DropdownMenuTrigger asChild>
                      <Button aria-haspopup="true" size="icon" variant="ghost">
                        <MoreHorizontal className="h-4 w-4" />
                        <span className="sr-only">Toggle menu</span>
                      </Button>
                    </DropdownMenuTrigger>
                    <DropdownMenuContent align="end">
                      <DropdownMenuLabel>Actions</DropdownMenuLabel>
                      <DropdownMenuItem>View details</DropdownMenuItem>
                      <DropdownMenuItem>Edit</DropdownMenuItem>
                      <DropdownMenuItem className="text-red-600">
                        Delete
                      </DropdownMenuItem>
                    </DropdownMenuContent>
                  </DropdownMenu>
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </CardContent>
    </Card>
  );
}
