import { cn } from "@/lib/utils";

export function Card({ className, children }: { className?: string; children: React.ReactNode }) {
  return (
    <div className={cn("rounded-card border border-slate-100 bg-white p-5 shadow-card", className)}>
      {children}
    </div>
  );
}
