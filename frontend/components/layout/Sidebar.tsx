"use client";

import {
  AlertTriangle,
  FileSearch,
  FileText,
  GitCompareArrows,
  LayoutDashboard,
  LogOut,
  ShieldCheck,
  UploadCloud,
  Users,
} from "lucide-react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { clearToken, getStoredUser } from "@/lib/api";
import { cn } from "@/lib/utils";

const NAV_ITEMS = [
  { href: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
  { href: "/search", label: "Knowledge Search", icon: FileSearch },
  { href: "/upload", label: "Document Upload", icon: UploadCloud },
  { href: "/compliance", label: "Compliance Center", icon: ShieldCheck },
  { href: "/contradictions", label: "Contradiction Center", icon: GitCompareArrows },
  { href: "/knowledge-gaps", label: "Knowledge Gap Center", icon: AlertTriangle },
  { href: "/reports", label: "Report Center", icon: FileText },
  { href: "/admin", label: "Admin Panel", icon: Users, adminOnly: true },
];

export function Sidebar() {
  const pathname = usePathname();
  const router = useRouter();
  const user = getStoredUser();

  const handleLogout = () => {
    clearToken();
    router.push("/login");
  };

  return (
    <aside className="flex h-screen w-64 flex-col bg-ink-950 text-slate-100">
      <div className="flex items-center gap-2 px-5 py-5">
        <div className="flex h-8 w-8 items-center justify-center rounded-md bg-accent font-display text-sm font-bold text-white">
          EK
        </div>
        <div>
          <div className="font-display text-sm font-semibold leading-none text-white">EKIP</div>
          <div className="mt-1 text-[11px] text-slate-400">Knowledge Intelligence</div>
        </div>
      </div>

      <nav className="mt-2 flex-1 space-y-0.5 px-3">
        {NAV_ITEMS.filter((item) => !item.adminOnly || user?.role === "admin").map((item) => {
          const Icon = item.icon;
          const active = pathname?.startsWith(item.href);
          return (
            <Link
              key={item.href}
              href={item.href}
              className={cn(
                "flex items-center gap-3 rounded-md px-3 py-2 text-sm transition-colors",
                active
                  ? "bg-ink-700 text-white"
                  : "text-slate-400 hover:bg-ink-800 hover:text-slate-100"
              )}
            >
              <Icon size={16} strokeWidth={2} />
              {item.label}
            </Link>
          );
        })}
      </nav>

      <div className="border-t border-ink-800 px-4 py-4">
        <div className="mb-3 text-xs">
          <div className="font-medium text-slate-200">{user?.full_name || "—"}</div>
          <div className="text-slate-500 capitalize">{user?.role || ""}</div>
        </div>
        <button
          onClick={handleLogout}
          className="flex w-full items-center gap-2 rounded-md px-3 py-2 text-sm text-slate-400 transition-colors hover:bg-ink-800 hover:text-slate-100"
        >
          <LogOut size={16} />
          Sign out
        </button>
      </div>
    </aside>
  );
}
