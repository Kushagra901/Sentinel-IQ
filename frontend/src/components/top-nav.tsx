'use client';

import React from 'react';
import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { ShieldAlert, Activity, Users, BarChart3, Database } from 'lucide-react';

export function TopNav() {
  const pathname = usePathname();

  const navItems = [
    { label: 'Alert Queue', href: '/', icon: ShieldAlert },
    { label: 'Metrics & Model', href: '/analytics', icon: BarChart3 },
  ];

  return (
    <header className="border-b border-surface-border bg-[#0b0f19] px-6 py-3.5 text-gray-200">
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-6">
          <Link href="/" className="flex items-center space-x-2.5 font-bold tracking-wide text-white">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-red-950/80 border border-red-500/40 text-red-400">
              <ShieldAlert className="h-5 w-5" />
            </div>
            <div>
              <span className="text-lg text-red-500">SENTINEL</span>
              <span className="text-lg font-mono text-gray-300">.AI</span>
              <span className="ml-2 rounded border border-gray-700 bg-gray-800/80 px-1.5 py-0.5 text-[10px] uppercase font-mono text-gray-400">
                UEBA v1.0
              </span>
            </div>
          </Link>

          <nav className="flex items-center space-x-1 pl-4">
            {navItems.map((item) => {
              const Icon = item.icon;
              const isActive = pathname === item.href;
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  className={`flex items-center space-x-2 rounded-md px-3 py-1.5 text-sm font-medium transition-colors ${
                    isActive
                      ? 'bg-blue-950/60 text-blue-400 border border-blue-800/50'
                      : 'text-gray-400 hover:bg-gray-800/50 hover:text-gray-200'
                  }`}
                >
                  <Icon className="h-4 w-4" />
                  <span>{item.label}</span>
                </Link>
              );
            })}
          </nav>
        </div>

        <div className="flex items-center space-x-4 text-xs font-mono">
          <div className="flex items-center space-x-2 rounded-md bg-emerald-950/40 border border-emerald-800/40 px-2.5 py-1 text-emerald-400">
            <span className="h-2 w-2 rounded-full bg-emerald-400 animate-pulse"></span>
            <span>REALTIME AGENT ONLINE</span>
          </div>

          <div className="text-gray-400 border-l border-gray-800 pl-4">
            ALERT BUDGET: <span className="text-white font-bold">1.0%</span>
          </div>
        </div>
      </div>
    </header>
  );
}
