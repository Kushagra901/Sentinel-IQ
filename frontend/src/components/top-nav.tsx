'use client';

import React from 'react';
import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { ShieldAlert, BarChart3 } from 'lucide-react';

export function TopNav() {
  const pathname = usePathname();

  const navItems = [
    { label: 'Alert Queue', href: '/', icon: ShieldAlert },
    { label: 'Metrics & Model', href: '/analytics', icon: BarChart3 },
  ];

  return (
    <header className="sticky top-0 z-50 border-b border-white/[0.06] bg-[#060a13]/80 backdrop-blur-xl">
      <div className="mx-auto flex h-16 max-w-[1680px] items-center justify-between px-6 lg:px-8">
        {/* Brand */}
        <div className="flex items-center gap-8">
          <Link href="/" className="flex items-center gap-3 group">
            <div className="relative flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-red-500/20 to-orange-500/10 border border-red-500/30 text-red-400 group-hover:border-red-400/50 transition-all duration-300">
              <ShieldAlert className="h-5 w-5" />
              <div className="absolute -top-0.5 -right-0.5 h-2 w-2 rounded-full bg-red-500 animate-pulse" />
            </div>
            <div className="flex items-baseline gap-1.5">
              <span className="text-[17px] font-bold tracking-tight text-white">SENTINEL</span>
              <span className="text-[17px] font-light text-slate-400">.AI</span>
              <span className="ml-2 rounded-full bg-white/[0.06] border border-white/[0.08] px-2.5 py-0.5 text-[10px] font-medium tracking-wider text-slate-500 uppercase">
                v1.0
              </span>
            </div>
          </Link>

          {/* Navigation tabs */}
          <nav className="flex items-center gap-1">
            {navItems.map((item) => {
              const Icon = item.icon;
              const isActive = pathname === item.href;
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  className={`relative flex items-center gap-2 rounded-lg px-4 py-2 text-sm font-medium transition-all duration-200 ${
                    isActive
                      ? 'text-blue-400 bg-blue-500/[0.08]'
                      : 'text-slate-400 hover:text-slate-200 hover:bg-white/[0.04]'
                  }`}
                >
                  <Icon className="h-4 w-4" />
                  <span>{item.label}</span>
                  {isActive && (
                    <div className="absolute bottom-0 left-3 right-3 h-[2px] bg-gradient-to-r from-blue-500 to-violet-500 rounded-full" />
                  )}
                </Link>
              );
            })}
          </nav>
        </div>

        {/* Status indicators */}
        <div className="flex items-center gap-5">
          <div className="flex items-center gap-2.5 rounded-full bg-emerald-500/[0.08] border border-emerald-500/20 px-3.5 py-1.5">
            <span className="relative flex h-2 w-2">
              <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-emerald-400 opacity-75" />
              <span className="relative inline-flex h-2 w-2 rounded-full bg-emerald-500" />
            </span>
            <span className="text-xs font-medium text-emerald-400 tracking-wide">ONLINE</span>
          </div>

          <div className="h-5 w-px bg-white/[0.08]" />

          <div className="text-xs text-slate-500 font-mono">
            BUDGET <span className="text-white font-semibold ml-1">1.0%</span>
          </div>
        </div>
      </div>
    </header>
  );
}
