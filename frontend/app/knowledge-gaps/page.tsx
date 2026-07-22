"use client";

import { useEffect, useState } from "react";
import { AlertTriangle } from "lucide-react";
import { AppShell } from "@/components/layout/AppShell";
import { TopBar } from "@/components/layout/TopBar";
import { Card } from "@/components/ui/Card";
import { api } from "@/lib/api";

interface Gap {
  id: string;
  topic: string;
  description: string | null;
  status: string;
  created_at: string;
}

export default function KnowledgeGapsPage() {
  const [gaps, setGaps] = useState<Gap[]>([]);

  useEffect(() => {
    api.get("/api/ai/knowledge-gaps").then(setGaps).catch(() => {});
  }, []);

  return (
    <AppShell>
      <TopBar
        title="Knowledge Gap Center"
        subtitle="Topics where real queries returned low-confidence results — likely missing documentation."
      />
      <div className="mx-auto max-w-3xl space-y-3 p-8">
        {gaps.length === 0 && (
          <Card>
            <p className="text-sm text-slate-400">No open knowledge gaps detected yet.</p>
          </Card>
        )}
        {gaps.map((g) => (
          <Card key={g.id} className="flex items-start gap-3">
            <AlertTriangle size={16} className="mt-0.5 shrink-0 text-warning" />
            <div>
              <div className="text-sm font-medium text-slate-800">{g.topic}</div>
              {g.description && <p className="mt-1 text-sm text-slate-500">{g.description}</p>}
              <div className="mt-2 text-xs text-slate-400">{new Date(g.created_at).toLocaleString()}</div>
            </div>
          </Card>
        ))}
      </div>
    </AppShell>
  );
}
