'use client';

import { usePathname } from 'next/navigation';
import Link from 'next/link';
import { Icons } from '@/components/icons';
import { cn } from '@/lib/utils';

const sidebarNavItems = [
  {
    title: 'Overview',
    href: '/dashboard',
    icon: Icons.layoutDashboard,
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
    title: 'Sustainable Products',
    href: '/products',
    icon: Icons.package,
  },
  {
    title: 'Goals',
    href: '/goals',
    icon: Icons.target,
  },
  {
    title: 'Settings',
    href: '/settings',
    icon: Icons.settings,
  },
];

export function Sidebar() {
  const pathname = usePathname();

  return (
    <div className="hidden w-56 border-r bg-background md:block">
      <div className="space-y-4 py-4">
        <div className="px-3 py-2">
          <div className="space-y-1">
            {sidebarNavItems.map((item) => {
              const Icon = item.icon;
              const isActive = pathname === item.href;
              
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  className={cn(
                    'group flex w-full items-center rounded-md px-3 py-2 text-sm font-medium hover:bg-accent hover:text-accent-foreground',
                    isActive ? 'bg-accent' : 'transparent'
                  )}
                >
                  <Icon className="mr-2 h-4 w-4" />
                  <span>{item.title}</span>
                </Link>
              );
            })}
          </div>
        </div>
      </div>
    </div>
  );
}
