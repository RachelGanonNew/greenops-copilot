'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { Icons } from '@/components/icons';
import { cn } from '@/lib/utils';
import { UserNav } from '@/components/user-nav';

const mainNavItems = [
  {
    title: 'Dashboard',
    href: '/dashboard',
    icon: Icons.dashboard,
  },
  {
    title: 'Transactions',
    href: '/transactions',
    icon: Icons.receipt,
  },
  {
    title: 'Carbon Footprint',
    href: '/footprint',
    icon: Icons.footprint,
  },
  {
    title: 'Products',
    href: '/products',
    icon: Icons.package,
  },
];

export function MainNav() {
  const pathname = usePathname();

  return (
    <div className="border-b">
      <div className="flex h-16 items-center px-4">
        <Link href="/" className="flex items-center space-x-2 mr-8">
          <Icons.leaf className="h-6 w-6 text-green-600" />
          <span className="font-bold text-xl">EcoCommit</span>
        </Link>
        
        <nav className="hidden md:flex items-center space-x-6 text-sm font-medium">
          {mainNavItems.map((item) => {
            const Icon = item.icon;
            const isActive = pathname?.startsWith(item.href);
            
            return (
              <Link
                key={item.href}
                href={item.href}
                className={cn(
                  'flex items-center space-x-2 transition-colors hover:text-primary',
                  isActive ? 'text-foreground' : 'text-foreground/60'
                )}
              >
                <Icon className="h-4 w-4" />
                <span>{item.title}</span>
              </Link>
            );
          })}
        </nav>
        
        <div className="ml-auto flex items-center space-x-4">
          <UserNav />
        </div>
      </div>
    </div>
  );
}
