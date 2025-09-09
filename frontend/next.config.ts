import type { NextConfig } from "next";
import { env } from './src/config/env';

const nextConfig: NextConfig = {
  // Application metadata
  metadata: {
    title: 'GreenOps Copilot',
    description: 'AI-powered GitHub repository optimization for cost and carbon efficiency',
  },
  
  // Enable React strict mode
  // Enable React strict mode
  reactStrictMode: true,
  
  // Disable ESLint during build
  eslint: {
    ignoreDuringBuilds: true,
  },
  
  // TypeScript configuration
  typescript: {
    ignoreBuildErrors: true, // Enable in production
  },
  
  // Environment variables
  env: {
    NEXTAUTH_URL: env.NEXTAUTH_URL,
    NEXTAUTH_SECRET: env.NEXTAUTH_SECRET,
  },
  
  // Images configuration
  images: {
    domains: [
      'avatars.githubusercontent.com',
      'lh3.googleusercontent.com',
      's.gravatar.com',
    ],
  },
  
  // Experimental features
  experimental: {
    // Optimize package imports
    optimizePackageImports: [
      '@radix-ui/react-dialog',
      '@radix-ui/react-dropdown-menu',
      '@radix-ui/react-slot',
      'class-variance-authority',
      'lucide-react',
      '@tremor/react',
    ],
    
    // Enable server actions
    serverActions: {
      bodySizeLimit: '2mb',
    },
    
    // Enable typed routes
    typedRoutes: true,
  },
  
  // Webpack configuration
  webpack: (config) => {
    // Add file loader for markdown files
    config.module.rules.push({
      test: /\.md$/,
      use: 'raw-loader',
    });
    
    return config;
  },
  
  // API routes configuration
  async rewrites() {
    return [
      // Handle API routes
      {
        source: '/api/:path*',
        destination: '/api/:path*',
      },
      // Handle authentication routes
      {
        source: '/auth/:path*',
        destination: '/auth/:path*',
      },
    ];
  },
  
  // Production optimizations
  productionBrowserSourceMaps: false, // Disable source maps in production
  compress: true, // Enable gzip compression
  poweredByHeader: false, // Remove X-Powered-By header
};

export default nextConfig;
