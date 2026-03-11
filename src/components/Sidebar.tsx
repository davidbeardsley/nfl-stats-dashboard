'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { NAV_ITEMS } from '@/lib/constants';
import { cn } from '@/lib/utils';
import { Trophy, BarChart3, Users, Calendar, LayoutDashboard } from 'lucide-react';

const ICONS = [LayoutDashboard, Trophy, BarChart3, Users, Calendar];

export default function Sidebar() {
  const pathname = usePathname();

  return (
    <aside className="hidden w-56 shrink-0 border-r border-gray-200 bg-white p-4 dark:border-gray-800 dark:bg-gray-950 lg:block">
      <nav className="flex flex-col gap-1">
        {NAV_ITEMS.map((item, i) => {
          const Icon = ICONS[i];
          const active = pathname === item.href || (item.href !== '/' && pathname.startsWith(item.href));
          return (
            <Link
              key={item.href}
              href={item.href}
              className={cn(
                'flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium transition-colors hover:bg-gray-100 dark:hover:bg-gray-800',
                active && 'bg-blue-50 text-blue-600 dark:bg-blue-950 dark:text-blue-400'
              )}
            >
              <Icon size={18} />
              {item.name}
            </Link>
          );
        })}
      </nav>
    </aside>
  );
}
