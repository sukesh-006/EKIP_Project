"use client";

export function TopBar({ title, subtitle }: { title: string; subtitle?: string }) {
  return (
    <header className="border-b border-slate-100 bg-white px-8 py-5">
      <h1 className="font-display text-xl font-semibold text-slate-900">{title}</h1>
      {subtitle && <p className="mt-0.5 text-sm text-slate-500">{subtitle}</p>}
    </header>
  );
}
