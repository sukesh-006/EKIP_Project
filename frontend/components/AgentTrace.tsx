"use client";

import { CheckCircle2, XCircle } from "lucide-react";
import { cn } from "@/lib/utils";

export interface TraceItem {
  agent_name: string;
  status: string;
  latency_ms: number;
}

/**
 * Signature UI element: a horizontal trace strip showing which agents ran
 * for a given query/action, in order, with status + latency. This is the
 * visual expression of the platform's core idea — every answer is the
 * output of an auditable multi-agent pipeline, not a black box.
 */
export function AgentTrace({ trace }: { trace: TraceItem[] }) {
  if (!trace?.length) return null;

  return (
    <div className="flex items-center gap-1.5 overflow-x-auto scrollbar-thin py-1">
      {trace.map((item, idx) => (
        <div key={`${item.agent_name}-${idx}`} className="flex items-center gap-1.5">
          <div
            className={cn(
              "flex items-center gap-1.5 whitespace-nowrap rounded-full border px-2.5 py-1 text-[11px] font-mono",
              item.status === "success"
                ? "border-success/30 bg-success-soft text-success"
                : "border-danger/30 bg-danger-soft text-danger"
            )}
          >
            {item.status === "success" ? <CheckCircle2 size={12} /> : <XCircle size={12} />}
            {item.agent_name.replace("Agent", "")}
            <span className="text-slate-400">{item.latency_ms}ms</span>
          </div>
          {idx < trace.length - 1 && <div className="h-px w-3 bg-slate-300" />}
        </div>
      ))}
    </div>
  );
}
