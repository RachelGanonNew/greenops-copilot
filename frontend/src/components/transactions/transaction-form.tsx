'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { CalendarIcon, Loader2 } from 'lucide-react';
import * as z from 'zod';
import { toast } from 'sonner';
import { transactionService, Transaction } from '@/lib/api/transactions';

import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select';
import {
  Form,
  FormControl,
  FormDescription,
  FormField,
  FormItem,
  FormLabel,
  FormMessage,
} from '@/components/ui/form';
import { Popover, PopoverContent, PopoverTrigger } from '@/components/ui/popover';
import { Calendar } from '@/components/ui/calendar';
import { format } from 'date-fns';
import { cn } from '@/lib/utils';
import { Icons } from '@/components/icons';

const sustainabilityImpactSchema = z.object({
  carbon_footprint_kg: z.number().min(0, 'Must be a positive number').optional(),
  water_usage_liters: z.number().min(0, 'Must be a positive number').optional(),
  waste_generated_kg: z.number().min(0, 'Must be a positive number').optional(),
  is_eco_friendly: z.boolean().default(false),
  eco_rating: z.number().min(0).max(10).optional(),
  sustainability_notes: z.string().optional(),
  certifications: z.array(z.string()).optional(),
});

const transactionFormSchema = z.object({
  amount: z.string().min(1, 'Amount is required'),
  currency: z.string().default('USD'),
  merchant: z.string().min(1, 'Merchant name is required'),
  category: z.string().min(1, 'Category is required'),
  date: z.date({
    required_error: 'A date is required.',
  }),
  description: z.string().optional(),
  sustainability_impact: sustainabilityImpactSchema.optional(),
});

const CERTIFICATION_OPTIONS = [
  'organic',
  'fair_trade',
  'rainforest_alliance',
  'carbon_neutral',
  'b_corp',
  'leed',
  'energy_star',
  'usda_organic',
  'non_gmo',
  'cruelty_free',
];

type TransactionFormValues = z.infer<typeof transactionFormSchema>;

const CATEGORIES = [
  { value: 'groceries', label: 'Groceries' },
  { value: 'shopping', label: 'Shopping' },
  { value: 'dining', label: 'Dining' },
  { value: 'transport', label: 'Transport' },
  { value: 'entertainment', label: 'Entertainment' },
  { value: 'bills', label: 'Bills' },
  { value: 'other', label: 'Other' },
];

const CURRENCIES = [
  { value: 'USD', label: 'USD ($)' },
  { value: 'EUR', label: 'EUR (€)' },
  { value: 'GBP', label: 'GBP (£)' },
  { value: 'JPY', label: 'JPY (¥)' },
];

interface TransactionFormProps {
  onSuccess?: () => void;
  initialData?: Partial<TransactionFormValues>;
}

export function TransactionForm({ onSuccess, initialData }: TransactionFormProps) {
  const router = useRouter();
  const [isLoading, setIsLoading] = useState(false);

  const form = useForm<TransactionFormValues>({
    resolver: zodResolver(transactionFormSchema),
    defaultValues: {
      sustainability_impact: {
        carbon_footprint_kg: undefined,
        water_usage_liters: undefined,
        waste_generated_kg: undefined,
        is_eco_friendly: false,
        eco_rating: undefined,
        sustainability_notes: '',
        certifications: [],
      },
      amount: '',
      currency: 'USD',
      merchant: '',
      category: '',
      date: new Date(),
      description: '',
      isSustainable: false,
      ...initialData,
    },
  });

  async function onSubmit(data: z.infer<typeof transactionFormSchema>) {
    try {
      setIsLoading(true);
      
      // Format the data for the API
      const transactionData = {
        amount: parseFloat(data.amount),
        currency: data.currency,
        merchant: data.merchant,
        category: data.category,
        date: data.date.toISOString(),
        description: data.description,
        source: 'manual' as const,
        carbonImpactKg: data.isSustainable ? -0.5 : 2.5, // Example values
        rawData: { isSustainable: data.isSustainable },
      };
      
      // Call the API with type assertion
      const response = await transactionService.createTransaction(transactionData as any);
      console.log('Transaction created:', response);
      
      // Show success message
      if (onSuccess) {
        onSuccess();
      } else {
        router.push('/transactions');
        // Show success toast
        toast.success('Transaction added successfully');
      }
    } catch (error) {
      console.error('Error submitting transaction:', error);
      // Show error toast
      toast.error('Failed to add transaction. Please try again.');
    } finally {
      setIsLoading(false);
    }
  }

  return (
    <Form {...form}>
      <form onSubmit={form.handleSubmit(onSubmit)} className="space-y-6">
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
          <FormField
            control={form.control}
            name="amount"
            render={({ field }) => (
              <FormItem>
                <FormLabel>Amount</FormLabel>
                <FormControl>
                  <div className="relative">
                    <span className="absolute left-3 top-1/2 -translate-y-1/2 text-muted-foreground">
                      {form.watch('currency') === 'USD' ? '$' : 
                       form.watch('currency') === 'EUR' ? '€' :
                       form.watch('currency') === 'GBP' ? '£' : '¥'}
                    </span>
                    <Input
                      type="number"
                      step="0.01"
                      placeholder="0.00"
                      className="pl-8"
                      {...field}
                    />
                  </div>
                </FormControl>
                <FormMessage />
              </FormItem>
            )}
          />

          <FormField
            control={form.control}
            name="currency"
            render={({ field }) => (
              <FormItem>
                <FormLabel>Currency</FormLabel>
                <Select onValueChange={field.onChange} defaultValue={field.value}>
                  <FormControl>
                    <SelectTrigger>
                      <SelectValue placeholder="Select currency" />
                    </SelectTrigger>
                  </FormControl>
                  <SelectContent>
                    {CURRENCIES.map((currency) => (
                      <SelectItem key={currency.value} value={currency.value}>
                        {currency.label}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
                <FormMessage />
              </FormItem>
            )}
          />

          <FormField
            control={form.control}
            name="merchant"
            render={({ field }) => (
              <FormItem>
                <FormLabel>Merchant</FormLabel>
                <FormControl>
                  <Input placeholder="e.g. Amazon, Whole Foods" {...field} />
                </FormControl>
                <FormMessage />
              </FormItem>
            )}
          />

          <FormField
            control={form.control}
            name="category"
            render={({ field }) => (
              <FormItem>
                <FormLabel>Category</FormLabel>
                <Select onValueChange={field.onChange} defaultValue={field.value}>
                  <FormControl>
                    <SelectTrigger>
                      <SelectValue placeholder="Select a category" />
                    </SelectTrigger>
                  </FormControl>
                  <SelectContent>
                    {CATEGORIES.map((category) => (
                      <SelectItem key={category.value} value={category.value}>
                        {category.label}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
                <FormMessage />
              </FormItem>
            )}
          />

          <FormField
            control={form.control}
            name="date"
            render={({ field }) => (
              <FormItem className="flex flex-col">
                <FormLabel>Date</FormLabel>
                <Popover>
                  <PopoverTrigger asChild>
                    <FormControl>
                      <Button
                        variant="outline"
                        className={cn(
                          'pl-3 text-left font-normal',
                          !field.value && 'text-muted-foreground'
                        )}
                      >
                        {field.value ? (
                          format(field.value, 'PPP')
                        ) : (
                          <span>Pick a date</span>
                        )}
                        <CalendarIcon className="ml-auto h-4 w-4 opacity-50" />
                      </Button>
                    </FormControl>
                  </PopoverTrigger>
                  <PopoverContent className="w-auto p-0" align="start">
                    <Calendar
                      mode="single"
                      selected={field.value}
                      onSelect={field.onChange}
                      disabled={(date) =>
                        date > new Date() || date < new Date('1900-01-01')
                      }
                      initialFocus
                    />
                  </PopoverContent>
                </Popover>
                <FormMessage />
              </FormItem>
            )}
          />

          <FormField
            control={form.control}
            name="description"
            render={({ field }) => (
              <FormItem className="md:col-span-2">
                <FormLabel>Description (Optional)</FormLabel>
                <FormControl>
                  <Input placeholder="Add a note about this transaction" {...field} />
                </FormControl>
                <FormMessage />
              </FormItem>
            )}
          />

          <div className="space-y-6">
            <h3 className="text-lg font-medium">Sustainability Impact</h3>
            
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <FormField
                control={form.control}
                name="sustainability_impact.carbon_footprint_kg"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>Carbon Footprint (kg CO₂e)</FormLabel>
                    <FormControl>
                      <Input
                        type="number"
                        step="0.01"
                        min="0"
                        placeholder="0.0"
                        {...field}
                        onChange={(e) => field.onChange(e.target.value ? Number(e.target.value) : '')}
                      />
                    </FormControl>
                    <FormMessage />
                  </FormItem>
                )}
              />

              <FormField
                control={form.control}
                name="sustainability_impact.water_usage_liters"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>Water Usage (liters)</FormLabel>
                    <FormControl>
                      <Input
                        type="number"
                        step="0.1"
                        min="0"
                        placeholder="0.0"
                        {...field}
                        onChange={(e) => field.onChange(e.target.value ? Number(e.target.value) : '')}
                      />
                    </FormControl>
                    <FormMessage />
                  </FormItem>
                )}
              />

              <FormField
                control={form.control}
                name="sustainability_impact.waste_generated_kg"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>Waste Generated (kg)</FormLabel>
                    <FormControl>
                      <Input
                        type="number"
                        step="0.1"
                        min="0"
                        placeholder="0.0"
                        {...field}
                        onChange={(e) => field.onChange(e.target.value ? Number(e.target.value) : '')}
                      />
                    </FormControl>
                    <FormMessage />
                  </FormItem>
                )}
              />

              <FormField
                control={form.control}
                name="sustainability_impact.eco_rating"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>Eco Rating (0-10)</FormLabel>
                    <FormControl>
                      <Input
                        type="number"
                        min="0"
                        max="10"
                        step="0.5"
                        placeholder="5.0"
                        {...field}
                        onChange={(e) => field.onChange(e.target.value ? Number(e.target.value) : '')}
                      />
                    </FormControl>
                    <FormMessage />
                  </FormItem>
                )}
              />
            </div>

            <FormField
              control={form.control}
              name="sustainability_impact.is_eco_friendly"
              render={({ field }) => (
                <FormItem className="flex flex-row items-start space-x-3 space-y-0 rounded-md border p-4">
                  <FormControl>
                    <input
                      type="checkbox"
                      checked={field.value}
                      onChange={field.onChange}
                      className="h-4 w-4 rounded border-gray-300 text-green-600 focus:ring-green-500"
                    />
                  </FormControl>
                  <div className="space-y-1 leading-none">
                    <FormLabel>Eco-friendly transaction</FormLabel>
                    <FormDescription>
                      Check if this transaction has a positive environmental impact
                    </FormDescription>
                  </div>
                </FormItem>
              )}
            />

            <FormField
              control={form.control}
              name="sustainability_impact.certifications"
              render={() => (
                <FormItem>
                  <div className="mb-4">
                    <FormLabel className="text-base">Certifications</FormLabel>
                    <FormDescription>
                      Select any relevant sustainability certifications
                    </FormDescription>
                  </div>
                  <div className="grid grid-cols-2 md:grid-cols-3 gap-2">
                    {CERTIFICATION_OPTIONS.map((cert) => (
                      <FormField
                        key={cert}
                        control={form.control}
                        name="sustainability_impact.certifications"
                        render={({ field }) => {
                          return (
                            <FormItem
                              key={cert}
                              className="flex flex-row items-start space-x-3 space-y-0"
                            >
                              <FormControl>
                                <input
                                  type="checkbox"
                                  checked={field.value?.includes(cert)}
                                  onChange={(e) => {
                                    return e.target.checked
                                      ? field.onChange([...(field.value || []), cert])
                                      : field.onChange(
                                          field.value?.filter(
                                            (value: string) => value !== cert
                                          )
                                        )
                                  }}
                                />
                              </FormControl>
                              <FormLabel className="text-sm font-normal">
                                {cert.split('_').map(word => word.charAt(0).toUpperCase() + word.slice(1)).join(' ')}
                              </FormLabel>
                            </FormItem>
                          )
                        }}
                      />
                    ))}
                  </div>
                  <FormMessage />
                </FormItem>
              )}
            />

            <FormField
              control={form.control}
              name="sustainability_impact.sustainability_notes"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>Sustainability Notes</FormLabel>
                  <FormControl>
                    <textarea
                      placeholder="Any additional notes about the environmental impact..."
                      className="resize-none"
                      {...field}
                    />
                  </FormControl>
                  <FormMessage />
                </FormItem>
              )}
            />
          </div>
        </div>

        <div className="flex justify-end space-x-4">
          <Button
            type="button"
            variant="outline"
            onClick={() => router.back()}
            disabled={isLoading}
          >
            Cancel
          </Button>
          <Button type="submit" disabled={isLoading}>
            {isLoading ? (
              <>
                <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                Saving...
              </>
            ) : (
              'Save Transaction'
            )}
          </Button>
        </div>
      </form>
    </Form>
  );
}
