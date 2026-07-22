"use client";

import { useState } from "react";
import { Search } from "lucide-react";
import { AppShell } from "@/components/layout/AppShell";
import { TopBar } from "@/components/layout/TopBar";
import { Card } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { AgentTrace, TraceItem } from "@/components/AgentTrace";
import { api } from "@/lib/api";

interface SourceChunk {
  chunk_id: string;
  document_id: string;
  filename: string;
  content: string;
  score: number;
}

interface QueryResult {
  query_id: string;
  answer: string;
  confidence_score: number;
  sources: SourceChunk[];
  trace: TraceItem[];
}

export default function SearchPage() {
  const [query, setQuery] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<QueryResult | null>(null);
  const [error, setError] = useState("");
  const [history, setHistory] = useState<QueryResult[]>([]);

  const handleAsk = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!query.trim()) return;
    setLoading(true);
    setError("");
    try {
      const res = await api.post("/api/search/query", { query });
      setResult(res);
      setHistory((h) => [res, ...h]);
      setQuery("");
    } catch (err: any) {
      setError(err.message || "Search failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <AppShell>
      <TopBar title="Knowledge Search" subtitle="Ask a question — answers are grounded in your organization's documents." />
      <div className="mx-auto max-w-3xl space-y-6 p-8">
        <form onSubmit={handleAsk} className="flex gap-2">
          <input
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="e.g. What is our remote work policy?"
            className="flex-1 rounded-md border border-slate-200 bg-white px-4 py-2.5 text-sm outline-none focus:border-accent focus:ring-1 focus:ring-accent"
          />
          <Button type="submit" disabled={loading}>
            <Search size={15} />
            {loading ? "Thinking…" : "Ask"}
          </Button>
        </form>

        {error && <p className="text-sm text-danger">{error}</p>}

        {history.map((item) => (
          <Card key={item.query_id}>
            <AgentTrace trace={item.trace} />
            <p className="mt-3 whitespace-pre-wrap text-sm leading-relaxed text-slate-800">{item.answer}</p>

            <div className="mt-4 flex items-center gap-2 text-xs text-slate-400">
              <span>Confidence: {(item.confidence_score * 100).toFixed(0)}%</span>
              <span>·</span>
              <span>{item.sources.length} source{item.sources.length === 1 ? "" : "s"}</span>
            </div>

            {item.sources.length > 0 && (
              <div className="mt-3 space-y-2 border-t border-slate-100 pt-3">
                {item.sources.map((s) => (
                  <div key={s.chunk_id} className="rounded-md bg-slate-50 p-3 text-xs">
                    <div className="mb-1 font-mono font-medium text-slate-600">{s.filename}</div>
                    <div className="line-clamp-2 text-slate-500">{s.content}</div>
                  </div>
                ))}
              </div>
            )}
          </Card>
        ))}

        {history.length === 0 && !loading && (
          <p className="text-center text-sm text-slate-400">
            No queries yet. Ask something about your organization's documents to get started.
          </p>
        )}
      </div>
    </AppShell>
  );
}
