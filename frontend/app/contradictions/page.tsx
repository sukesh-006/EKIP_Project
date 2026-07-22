"use client";

import { useEffect, useState } from "react";
import { AppShell } from "@/components/layout/AppShell";
import { TopBar } from "@/components/layout/TopBar";
import { Card } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { Badge } from "@/components/ui/Badge";
import { api } from "@/lib/api";

interface DocOption {
  id: string;
  filename: string;
}
interface Contradiction {
  id: string;
  description: string;
  severity: string;
  status: string;
  created_at: string;
}

const SEVERITY_TONE: Record<string, "success" | "warning" | "danger"> = {
  low: "success",
  medium: "warning",
  high: "danger",
};

export default function ContradictionsPage() {
  const [documents, setDocuments] = useState<DocOption[]>([]);
  const [docA, setDocA] = useState("");
  const [docB, setDocB] = useState("");
  const [contradictions, setContradictions] = useState<Contradiction[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const load = () => api.get("/api/ai/contradictions").then(setContradictions).catch(() => {});

  useEffect(() => {
    api.get("/api/documents").then(setDocuments).catch(() => {});
    load();
  }, []);

  const handleCheck = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError("");
    try {
      await api.post("/api/ai/contradictions/check", { document_a_id: docA, document_b_id: docB });
      load();
    } catch (err: any) {
      setError(err.message || "Contradiction check failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <AppShell>
      <TopBar title="Contradiction Center" subtitle="Detect conflicting statements between two documents." />
      <div className="mx-auto max-w-3xl space-y-6 p-8">
        <Card>
          <form onSubmit={handleCheck} className="space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <Select label="Document A" value={docA} onChange={setDocA} documents={documents} />
              <Select label="Document B" value={docB} onChange={setDocB} documents={documents} />
            </div>
            <Button type="submit" disabled={loading || !docA || !docB}>
              {loading ? "Checking…" : "Run contradiction check"}
            </Button>
          </form>
          {error && <p className="mt-3 text-sm text-danger">{error}</p>}
        </Card>

        <Card>
          <h3 className="mb-3 font-display text-sm font-semibold text-slate-700">
            Detected contradictions ({contradictions.length})
          </h3>
          <div className="space-y-3">
            {contradictions.length === 0 && <p className="text-sm text-slate-400">None found yet.</p>}
            {contradictions.map((c) => (
              <div key={c.id} className="rounded-md border border-slate-100 p-3">
                <div className="mb-1 flex items-center justify-between">
                  <Badge tone={SEVERITY_TONE[c.severity] || "neutral"}>{c.severity} severity</Badge>
                  <span className="text-xs text-slate-400">{new Date(c.created_at).toLocaleDateString()}</span>
                </div>
                <p className="text-sm text-slate-700">{c.description}</p>
              </div>
            ))}
          </div>
        </Card>
      </div>
    </AppShell>
  );
}

function Select({
  label,
  value,
  onChange,
  documents,
}: {
  label: string;
  value: string;
  onChange: (v: string) => void;
  documents: DocOption[];
}) {
  return (
    <div>
      <label className="mb-1.5 block text-xs font-medium text-slate-600">{label}</label>
      <select
        value={value}
        onChange={(e) => onChange(e.target.value)}
        className="w-full rounded-md border border-slate-200 px-3 py-2 text-sm outline-none focus:border-accent"
      >
        <option value="">Select a document…</option>
        {documents.map((d) => (
          <option key={d.id} value={d.id}>
            {d.filename}
          </option>
        ))}
      </select>
    </div>
  );
}
