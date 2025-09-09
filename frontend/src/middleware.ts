import { authMiddleware } from '@descope/nextjs-sdk/server';
import { NextResponse } from 'next/server';

export default authMiddleware({
  redirectUrl: '/auth/sign-in',
  publicRoutes: [
    '/',
    '/auth/sign-in',
    '/auth/sign-up',
    '/auth/forgot-password',
    '/auth/reset-password',
    '/api/auth/callback/descope',
    '/api/auth/signout',
    '/api/webhook',
  ],
  onAuthError: (error) => {
    console.error('Auth error:', error);
    return NextResponse.redirect(new URL('/auth/sign-in?error=unauthorized', '/'));
  },
});

export const config = {
  matcher: [
    '/((?!_next/static|_next/image|favicon.ico|.*\.(?:svg|png|jpg|jpeg|gif|webp)$).*)',
  ],
};
