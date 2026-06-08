"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

const links = [
  { href: "/dashboard", label: "Forecast", desc: "Today's risk" },
  { href: "/components", label: "Agents", desc: "Who is in sync" },
  { href: "/alerts", label: "Alerts", desc: "Warnings" },
  { href: "/history", label: "History", desc: "Past data" },
  { href: "/backtest", label: "Validation", desc: "Model proof" },
  { href: "/guide", label: "About", desc: "Methodology" },
];

export function Nav() {
  const path = usePathname();

  return (
    <nav className="sticky top-0 z-50 border-b border-slate-800 bg-slate-950/90 px-6 py-3 backdrop-blur-md">
      <div className="mx-auto flex max-w-6xl items-center justify-between">
        <Link href="/dashboard" className="group">
          <p className="text-lg font-bold tracking-tight text-white group-hover:text-blue-400">ESI-EWS</p>
          <p className="text-[10px] uppercase tracking-widest text-slate-500">Early Warning System</p>
        </Link>
        <div className="hidden gap-1 md:flex">
          {links.map((l) => {
            const active = path === l.href || path === `${l.href}/`;
            return (
              <Link
                key={l.href}
                href={l.href}
                className={`rounded-lg px-3 py-2 text-sm transition-colors ${
                  active
                    ? "bg-blue-500/20 text-blue-300"
                    : "text-slate-400 hover:bg-slate-800 hover:text-white"
                }`}
              >
                <span className="font-medium">{l.label}</span>
              </Link>
            );
          })}
        </div>
        <div className="flex gap-2 md:hidden">
          {links.slice(0, 4).map((l) => (
            <Link key={l.href} href={l.href} className="text-xs text-slate-400 hover:text-white">
              {l.label}
            </Link>
          ))}
        </div>
      </div>
    </nav>
  );
}
