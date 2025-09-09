'use client';

import { useState, useCallback, useEffect } from 'react';
import { 
  CarbonFootprint, 
  CarbonFootprintFilters, 
  CarbonFootprintSummary,
  carbonFootprintService 
} from '@/lib/api';

export const useCarbonFootprint = (userId: string, initialFilters?: CarbonFootprintFilters) => {
  const [footprint, setFootprint] = useState<CarbonFootprint | null>(null);
  const [summary, setSummary] = useState<CarbonFootprintSummary | null>(null);
  const [history, setHistory] = useState<CarbonFootprint[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<Error | null>(null);
  const [filters, setFilters] = useState<CarbonFootprintFilters>({
    groupBy: 'month',
    ...initialFilters,
  });

  // Fetch current carbon footprint
  const fetchFootprint = useCallback(async (customFilters?: Partial<CarbonFootprintFilters>) => {
    const mergedFilters = { ...filters, ...customFilters };
    setIsLoading(true);
    setError(null);
    
    try {
      const data = await carbonFootprintService.getFootprint(userId, mergedFilters);
      setFootprint(data);
      return data;
    } catch (err) {
      const error = err instanceof Error ? err : new Error('Failed to fetch carbon footprint');
      setError(error);
      throw error;
    } finally {
      setIsLoading(false);
    }
  }, [userId, filters]);

  // Fetch carbon footprint summary
  const fetchSummary = useCallback(async (period: 'week' | 'month' | 'year' = 'month') => {
    setIsLoading(true);
    setError(null);
    
    try {
      const data = await carbonFootprintService.getFootprintSummary(userId, period);
      setSummary(data);
      return data;
    } catch (err) {
      const error = err instanceof Error ? err : new Error('Failed to fetch carbon footprint summary');
      setError(error);
      throw error;
    } finally {
      setIsLoading(false);
    }
  }, [userId]);

  // Fetch carbon footprint history
  const fetchHistory = useCallback(async (customFilters?: Partial<CarbonFootprintFilters>) => {
    const mergedFilters = { ...filters, ...customFilters };
    setIsLoading(true);
    setError(null);
    
    try {
      const data = await carbonFootprintService.getFootprintHistory(userId, mergedFilters);
      setHistory(data);
      return data;
    } catch (err) {
      const error = err instanceof Error ? err : new Error('Failed to fetch carbon footprint history');
      setError(error);
      throw error;
    } finally {
      setIsLoading(false);
    }
  }, [userId, filters]);

  // Calculate carbon savings
  const calculateSavings = useCallback(async (
    originalItems: Array<{
      name: string;
      category: string;
      amount: number;
      currency: string;
    }>,
    alternativeItems: Array<{
      name: string;
      category: string;
      amount: number;
      currency: string;
    }>
  ) => {
    setIsLoading(true);
    setError(null);
    
    try {
      return await carbonFootprintService.calculateSavings(originalItems, alternativeItems);
    } catch (err) {
      const error = err instanceof Error ? err : new Error('Failed to calculate carbon savings');
      setError(error);
      throw error;
    } finally {
      setIsLoading(false);
    }
  }, []);

  // Update filters and refetch data
  const updateFilters = useCallback((newFilters: Partial<CarbonFootprintFilters>) => {
    setFilters(prev => ({
      ...prev,
      ...newFilters,
    }));
  }, []);

  // Initial data fetch
  useEffect(() => {
    if (userId) {
      fetchFootprint();
      fetchSummary();
      fetchHistory();
    }
  }, [userId, fetchFootprint, fetchSummary, fetchHistory]);

  return {
    footprint,
    summary,
    history,
    isLoading,
    error,
    filters,
    fetchFootprint,
    fetchSummary,
    fetchHistory,
    calculateSavings,
    updateFilters,
  };
};

export default useCarbonFootprint;
