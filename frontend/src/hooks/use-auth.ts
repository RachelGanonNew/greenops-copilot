'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { useSession } from '@descope/nextjs-sdk/client';
import { authService } from '@/lib/api';
import { User } from '@/lib/api/user';

export const useAuth = (requireAuth = false) => {
  const { isAuthenticated, isSessionLoading } = useSession();
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const router = useRouter();

  // Check if user is authenticated and fetch user data
  useEffect(() => {
    const checkAuth = async () => {
      try {
        if (isAuthenticated) {
          const userData = await authService.getCurrentUser();
          setUser(userData);
        } else if (requireAuth) {
          router.push('/auth/sign-in');
        }
      } catch (error) {
        console.error('Failed to fetch user data:', error);
        if (requireAuth) {
          router.push('/auth/sign-in');
        }
      } finally {
        setIsLoading(false);
      }
    };

    if (!isSessionLoading) {
      checkAuth();
    }
  }, [isAuthenticated, isSessionLoading, requireAuth, router]);

  const login = async (email: string, password: string) => {
    try {
      const { user, token, refreshToken } = await authService.login({
        email,
        password,
      });
      authService.setAuthTokens(token, refreshToken);
      setUser(user);
      return { success: true };
    } catch (error) {
      console.error('Login failed:', error);
      return { success: false, error: error instanceof Error ? error.message : 'Login failed' };
    }
  };

  const register = async (name: string, email: string, password: string) => {
    try {
      const { user, token, refreshToken } = await authService.register({
        name,
        email,
        password,
      });
      authService.setAuthTokens(token, refreshToken);
      setUser(user);
      return { success: true };
    } catch (error) {
      console.error('Registration failed:', error);
      return { success: false, error: error instanceof Error ? error.message : 'Registration failed' };
    }
  };

  const logout = async () => {
    try {
      await authService.logout();
      authService.clearAuthTokens();
      setUser(null);
      router.push('/auth/sign-in');
      return { success: true };
    } catch (error) {
      console.error('Logout failed:', error);
      return { success: false, error: error instanceof Error ? error.message : 'Logout failed' };
    }
  };

  return {
    user,
    isAuthenticated,
    isLoading: isSessionLoading || isLoading,
    login,
    register,
    logout,
  };
};

export default useAuth;
