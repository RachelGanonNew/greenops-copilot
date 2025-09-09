'use client';

import { useState, useCallback, useEffect } from 'react';
import { 
  SustainableProduct, 
  ProductFilters, 
  ProductComparison,
  productService 
} from '@/lib/api';

export const useSustainableProducts = (initialFilters?: ProductFilters) => {
  const [products, setProducts] = useState<SustainableProduct[]>([]);
  const [product, setProduct] = useState<SustainableProduct | null>(null);
  const [recommendedProducts, setRecommendedProducts] = useState<SustainableProduct[]>([]);
  const [categories, setCategories] = useState<string[]>([]);
  const [certifications, setCertifications] = useState<string[]>([]);
  const [comparison, setComparison] = useState<ProductComparison[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<Error | null>(null);
  const [filters, setFilters] = useState<ProductFilters>({
    limit: 12,
    offset: 0,
    sortBy: 'sustainabilityScore',
    sortOrder: 'desc',
    ...initialFilters,
  });

  // Search for sustainable products
  const searchProducts = useCallback(async (searchFilters?: ProductFilters) => {
    const mergedFilters = { ...filters, ...searchFilters };
    setIsLoading(true);
    setError(null);
    
    try {
      const data = await productService.searchProducts(mergedFilters);
      setProducts(data);
      return data;
    } catch (err) {
      const error = err instanceof Error ? err : new Error('Failed to search products');
      setError(error);
      throw error;
    } finally {
      setIsLoading(false);
    }
  }, [filters]);

  // Get product by ID
  const getProductById = useCallback(async (id: string) => {
    setIsLoading(true);
    setError(null);
    
    try {
      const data = await productService.getProductById(id);
      setProduct(data);
      return data;
    } catch (err) {
      const error = err instanceof Error ? err : new Error('Failed to fetch product');
      setError(error);
      throw error;
    } finally {
      setIsLoading(false);
    }
  }, []);

  // Get recommended products for a user
  const getRecommendedProducts = useCallback(async (userId: string, limit: number = 4) => {
    setIsLoading(true);
    setError(null);
    
    try {
      const data = await productService.getRecommendedProducts(userId, limit);
      setRecommendedProducts(data);
      return data;
    } catch (err) {
      const error = err instanceof Error ? err : new Error('Failed to fetch recommended products');
      setError(error);
      throw error;
    } finally {
      setIsLoading(false);
    }
  }, []);

  // Compare a product with alternatives
  const compareWithAlternatives = useCallback(async (productName: string, category?: string) => {
    setIsLoading(true);
    setError(null);
    
    try {
      const data = await productService.compareWithAlternatives(productName, category);
      setComparison(data);
      return data;
    } catch (err) {
      const error = err instanceof Error ? err : new Error('Failed to compare products');
      setError(error);
      throw error;
    } finally {
      setIsLoading(false);
    }
  }, []);

  // Get product categories
  const fetchCategories = useCallback(async () => {
    try {
      const data = await productService.getCategories();
      setCategories(data);
      return data;
    } catch (err) {
      console.error('Failed to fetch categories:', err);
      return [];
    }
  }, []);

  // Get product certifications
  const fetchCertifications = useCallback(async () => {
    try {
      const data = await productService.getCertifications();
      setCertifications(data);
      return data;
    } catch (err) {
      console.error('Failed to fetch certifications:', err);
      return [];
    }
  }, []);

  // Get similar products
  const getSimilarProducts = useCallback(async (productId: string, limit: number = 4) => {
    try {
      return await productService.getSimilarProducts(productId, limit);
    } catch (err) {
      console.error('Failed to fetch similar products:', err);
      return [];
    }
  }, []);

  // Update filters and search
  const updateFilters = useCallback((newFilters: Partial<ProductFilters>) => {
    setFilters(prev => ({
      ...prev,
      ...newFilters,
    }));
  }, []);

  // Initial data fetch
  useEffect(() => {
    searchProducts();
    fetchCategories();
    fetchCertifications();
  }, [searchProducts, fetchCategories, fetchCertifications]);

  return {
    products,
    product,
    recommendedProducts,
    categories,
    certifications,
    comparison,
    isLoading,
    error,
    filters,
    searchProducts,
    getProductById,
    getRecommendedProducts,
    compareWithAlternatives,
    getSimilarProducts,
    updateFilters,
  };
};

export default useSustainableProducts;
