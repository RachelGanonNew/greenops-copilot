'use client';

import { ForgotPasswordForm } from '@/components/auth/forgot-password-form';
import { AuthLayout } from '@/components/auth/auth-layout';

export default function ForgotPasswordPage() {
  return (
    <AuthLayout
      title="Forgot your password?"
      description="No worries, we'll send you reset instructions."
    >
      <ForgotPasswordForm />
    </AuthLayout>
  );
}
