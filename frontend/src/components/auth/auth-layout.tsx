import { ReactNode } from 'react';
import { Icons } from '@/components/icons';
import Link from 'next/link';

interface AuthLayoutProps {
  children: ReactNode;
  title: string;
  description?: string;
}

export function AuthLayout({ children, title, description }: AuthLayoutProps) {
  return (
    <div className="min-h-screen flex">
      <div className="hidden lg:flex lg:w-1/2 bg-gradient-to-br from-green-600 to-green-800 p-12 flex-col justify-between">
        <Link href="/" className="flex items-center text-white text-xl font-medium">
          <Icons.leaf className="mr-2 h-8 w-8" />
          EcoCommit
        </Link>
        <div className="text-white">
          <blockquote className="space-y-2">
            <p className="text-xl">"Track and reduce your carbon footprint with every purchase."</p>
            <footer className="text-sm opacity-80">The EcoCommit Team</footer>
          </blockquote>
        </div>
      </div>
      
      <div className="w-full lg:w-1/2 flex items-center justify-center p-8">
        <div className="w-full max-w-md space-y-8">
          <div className="text-center">
            <h1 className="text-2xl font-bold">{title}</h1>
            {description && <p className="mt-2 text-muted-foreground">{description}</p>}
          </div>
          {children}
        </div>
      </div>
    </div>
  );
}
