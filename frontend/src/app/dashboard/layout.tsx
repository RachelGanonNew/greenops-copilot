'use client';

import { useSession } from '@descope/nextjs-sdk/client';
import { useRouter } from 'next/navigation';
import { useEffect } from 'react';

import { MainNav } from '@/components/main-nav';
import { UserNav } from '@/components/user-nav';
import { Sidebar } from '@/components/sidebar';

export default function DashboardLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  const { isAuthenticated, isSessionLoading } = useSession();
  const router = useRouter();

  useEffect(() => {
    if (!isSessionLoading && !isAuthenticated) {
      router.push('/auth/sign-in');
    }
  }, [isAuthenticated, isSessionLoading, router]);

  if (isSessionLoading) {
    return (
      <div className="flex h-screen w-full flex-col items-center justify-center space-y-4">
        <h1 className="text-2xl font-bold text-green-600 dark:text-green-400">GreenOps Copilot</h1>
        <div className="h-8 w-8 animate-spin rounded-full border-4 border-green-500 border-t-transparent" />
      </div>
    );
  }

  if (!isAuthenticated) {
    return null; // Will be redirected by the effect
  }

  return (
    <div className="flex min-h-screen flex-col">
      <div className="border-b">
        <div className="flex h-16 items-center px-4">
          <div className="flex items-center space-x-6">
            <div className="flex items-center space-x-2">
              <span className="text-xl font-bold text-green-600 dark:text-green-400">GreenOps</span>
              <span className="text-xl font-light">Copilot</span>
            </div>
            <MainNav />
          </div>
          <div className="ml-auto flex items-center space-x-4">
            <UserNav />
          </div>
        </div>
      </div>
      <div className="flex flex-1">
        <Sidebar />
        <main className="flex-1 p-8 pt-6">{children}</main>
      </div>
    </div>
  );
}
