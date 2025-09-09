'use client';

import { useState, useCallback } from 'react';
import { Transaction, TransactionFilters } from '@/lib/api/transactions';
import { transactionService } from '@/lib/api';

export const useTransactions = (initialFilters?: TransactionFilters) => {
  const [transactions, setTransactions] = useState<Transaction[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<Error | null>(null);
  const [filters, setFilters] = useState<TransactionFilters>({
    limit: 10,
    offset: 0,
    sortBy: 'date',
    sortOrder: 'desc',
    ...initialFilters,
  });

  // Fetch transactions with current filters
  const fetchTransactions = useCallback(async (customFilters?: Partial<TransactionFilters>) => {
    const mergedFilters = { ...filters, ...customFilters };
    setIsLoading(true);
    setError(null);
    
    try {
      const data = await transactionService.getTransactions(mergedFilters);
      setTransactions(data);
      return data;
    } catch (err) {
      const error = err instanceof Error ? err : new Error('Failed to fetch transactions');
      setError(error);
      throw error;
    } finally {
      setIsLoading(false);
    }
  }, [filters]);

  // Create a new transaction
  const createTransaction = useCallback(async (transactionData: Omit<Transaction, 'id' | 'createdAt' | 'updatedAt'>) => {
    setIsLoading(true);
    setError(null);
    
    try {
      const newTransaction = await transactionService.createTransaction(transactionData);
      setTransactions(prev => [newTransaction, ...prev]);
      return newTransaction;
    } catch (err) {
      const error = err instanceof Error ? err : new Error('Failed to create transaction');
      setError(error);
      throw error;
    } finally {
      setIsLoading(false);
    }
  }, []);

  // Update an existing transaction
  const updateTransaction = useCallback(async (id: string, updates: Partial<Transaction>) => {
    setIsLoading(true);
    setError(null);
    
    try {
      const updatedTransaction = await transactionService.updateTransaction(id, updates);
      setTransactions(prev => 
        prev.map(tx => tx.id === id ? updatedTransaction : tx)
      );
      return updatedTransaction;
    } catch (err) {
      const error = err instanceof Error ? err : new Error('Failed to update transaction');
      setError(error);
      throw error;
    } finally {
      setIsLoading(false);
    }
  }, []);

  // Delete a transaction
  const deleteTransaction = useCallback(async (id: string) => {
    setIsLoading(true);
    setError(null);
    
    try {
      await transactionService.deleteTransaction(id);
      setTransactions(prev => prev.filter(tx => tx.id !== id));
      return true;
    } catch (err) {
      const error = err instanceof Error ? err : new Error('Failed to delete transaction');
      setError(error);
      throw error;
    } finally {
      setIsLoading(false);
    }
  }, []);

  // Upload receipt and create transaction
  const uploadReceipt = useCallback(async (file: File) => {
    setIsLoading(true);
    setError(null);
    
    try {
      const { transaction } = await transactionService.uploadReceipt(file);
      setTransactions(prev => [transaction, ...prev]);
      return transaction;
    } catch (err) {
      const error = err instanceof Error ? err : new Error('Failed to upload receipt');
      setError(error);
      throw error;
    } finally {
      setIsLoading(false);
    }
  }, []);

  // Update filters and refetch
  const updateFilters = useCallback((newFilters: Partial<TransactionFilters>) => {
    setFilters(prev => ({
      ...prev,
      ...newFilters,
    }));
  }, []);

  return {
    transactions,
    isLoading,
    error,
    filters,
    fetchTransactions,
    createTransaction,
    updateTransaction,
    deleteTransaction,
    uploadReceipt,
    updateFilters,
  };
};

export default useTransactions;
