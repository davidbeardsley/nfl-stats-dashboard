'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { Menu, X } from 'lucide-react';
import { useState } from 'react';
import { NAV_ITEMS } from '@/lib/constants';
import { cn } from '@/lib/utils';
import DarkModeToggle from './DarkModeToggle';

export default function Navbar() {
  const pathname = usePathname();
  const [open, setOpen] = useState(false);

  return (
    <nav className="sticky top-0 z-50 border-b border-gray-200 bg-white/80 backdrop-blur dark:border-gray-800 dark:bg-gray-950/80">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-3">
        <Link href="/" className="text-xl font-bold text-blue-600 dark:text-blue-400">
          NFL Dashboard
        </Link>
        <div className="hidden items-center gap-1 md:flex">
          {NAV_ITEMS.map((item) => (
            <Link
              key={item.href}
              href={item.href}
              className={cn(
                'rounded-lg px-3 py-2 text-sm font-medium transition-colors hover:bg-gray-100 dark:hover:bg-gray-800',
                (pathname === item.href || (item.href !== '/' && pathname.startsWith(item.href))) &&
                  'bg-blue-50 text-blue-600 dark:bg-blue-950 dark:text-blue-400'
              )}
            >
              {item.name}
            </Link>
          ))}
          <DarkModeToggle />
        </div>
        <div className="flex items-center gap-2 md:hidden">
          <DarkModeToggle />
          <button onClick={() => setOpen(!open)} className="rounded-lg p-2 hover:bg-gray-200 dark:hover:bg-gray-700">
            {open ? <X size={20} /> : <Menu size={20} />}
          </button>
        </div>
      </div>
      {open && (
        <div className="border-t border-gray-200 px-4 pb-3 dark:border-gray-800 md:hidden">
          {NAV_ITEMS.map((item) => (
            <Link
              key={item.href}
              href={item.href}
              onClick={() => setOpen(false)}
              className={cn(
                'block rounded-lg px-3 py-2 text-sm font-medium hover:bg-gray-100 dark:hover:bg-gray-800',
                (pathname === item.href || (item.href !== '/' && pathname.startsWith(item.href))) &&
                  'bg-blue-50 text-blue-600 dark:bg-blue-950 dark:text-blue-400'
              )}
            >
              {item.name}
            </Link>
          ))}
        </div>
      )}
    </nav>
  );
}
