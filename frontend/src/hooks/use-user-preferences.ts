'use client';

import { useState, useCallback, useEffect } from 'react';
import { UserPreferences, userService } from '@/lib/api';

export const useUserPreferences = (userId: string) => {
  const [preferences, setPreferences] = useState<Partial<UserPreferences>>({
    theme: 'system',
    currency: 'USD',
    carbonUnit: 'kg',
    distanceUnit: 'km',
    notifications: {
      email: true,
      push: true,
      weeklyReport: true,
      carbonThreshold: null,
      spendingThreshold: null,
    },
  });
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<Error | null>(null);

  // Fetch user preferences
  const fetchPreferences = useCallback(async () => {
    if (!userId) return;
    
    setIsLoading(true);
    setError(null);
    
    try {
      const userData = await userService.getCurrentUser();
      if (userData.preferences) {
        setPreferences(prev => ({
          ...prev,
          ...userData.preferences,
        }));
      }
      return userData.preferences;
    } catch (err) {
      const error = err instanceof Error ? err : new Error('Failed to fetch user preferences');
      setError(error);
      throw error;
    } finally {
      setIsLoading(false);
    }
  }, [userId]);

  // Update user preferences
  const updatePreferences = useCallback(async (updates: Partial<UserPreferences>) => {
    setIsLoading(true);
    setError(null);
    
    try {
      const updatedPreferences = await userService.updatePreferences(updates);
      setPreferences(prev => ({
        ...prev,
        ...updatedPreferences,
      }));
      return updatedPreferences;
    } catch (err) {
      const error = err instanceof Error ? err : new Error('Failed to update preferences');
      setError(error);
      throw error;
    } finally {
      setIsLoading(false);
    }
  }, []);

  // Update a single preference
  const updatePreference = useCallback(<K extends keyof UserPreferences>(
    key: K,
    value: UserPreferences[K]
  ) => {
    return updatePreferences({ [key]: value } as Partial<UserPreferences>);
  }, [updatePreferences]);

  // Toggle a boolean preference
  const togglePreference = useCallback(<K extends keyof UserPreferences>(
    key: K,
    value?: boolean
  ) => {
    return updatePreferences(prev => ({
      [key]: value ?? !prev[key]
    } as unknown as Partial<UserPreferences>));
  }, [updatePreferences]);

  // Update notification settings
  const updateNotificationSettings = useCallback((updates: Partial<UserPreferences['notifications']>) => {
    return updatePreferences({
      notifications: {
        ...preferences.notifications,
        ...updates,
      },
    });
  }, [preferences.notifications, updatePreferences]);;

  // Initial fetch
  useEffect(() => {
    fetchPreferences();
  }, [fetchPreferences]);

  return {
    preferences,
    isLoading,
    error,
    fetchPreferences,
    updatePreferences,
    updatePreference,
    togglePreference,
    updateNotificationSettings,
  };
};

export default useUserPreferences;
