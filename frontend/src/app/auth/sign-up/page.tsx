'use client';

import { useRouter } from 'next/navigation';
import { useSession } from '@descope/nextjs-sdk/client';
import { useEffect } from 'react';

import { SignUpForm } from '@/components/auth/signup-form';
import { AuthLayout } from '@/components/auth/auth-layout';

export default function SignUpPage() {
  const { isAuthenticated, isSessionLoading } = useSession();
  const router = useRouter();

  useEffect(() => {
    if (isAuthenticated) {
      router.push('/dashboard');
    }
  }, [isAuthenticated, router]);

  if (isSessionLoading) {
    return (
      <div className="flex h-screen w-full items-center justify-center">
        <div className="h-8 w-8 animate-spin rounded-full border-4 border-green-500 border-t-transparent" />
      </div>
    );
  }

  return (
    <AuthLayout
      title="Create an account"
      description="Enter your details to create your account"
    >
      <SignUpForm />
      
      <div className="relative mt-6">
        <div className="absolute inset-0 flex items-center">
          <span className="w-full border-t" />
        </div>
        <div className="relative flex justify-center text-xs uppercase">
          <span className="bg-background px-2 text-muted-foreground">
            Already have an account?
          </span>
        </div>
      </div>
      
      <div className="mt-6 text-center">
        <a
          href="/auth/sign-in"
          className="font-medium text-green-600 hover:underline dark:text-green-500"
        >
          Sign in to your account
        </a>
      </div>
    </AuthLayout>
  );
}
