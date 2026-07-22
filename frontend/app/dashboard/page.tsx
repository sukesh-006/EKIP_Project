"use client";

import { useEffect, useState } from "react";
import { Bar, BarChart, CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { AppShell } from "@/components/layout/AppShell";
import { TopBar } from "@/components/layout/TopBar";
import { Card } from "@/components/ui/Card";
import { StatCard } from "@/components/ui/Badge";
import { api, getStoredUser } from "@/lib/api";

interface Analytics {
  total_documents: number;
  total_queries: number;
  avg_confidence: number;
  open_knowledge_gaps: number;
  open_contradictions: number;
  queries_last_7_days: { date: string; count: number }[];
  top_agent_latency_ms: Record<string, number>;
}

export default function DashboardPage() {
  const [analytics, setAnalytics] = useState<Analytics | null>(null);
  const [restricted, setRestricted] = useState(false);
  const [history, setHistory] = useState<any[]>([]);
  const user = getStoredUser();

  useEffect(() => {
    api
      .get("/api/admin/analytics")
      .then(setAnalytics)
      .catch(() => {
        setRestricted(true);
        api.get("/api/search/history").then(setHistory).catch(() => {});
      });
  }, []);

  return (
    <AppShell>
      <TopBar
        title={`Welcome back${user?.full_name ? ", " + user.full_name.split(" ")[0] : ""}`}
        subtitle="Organization knowledge health at a glance."
      />
      <div className="space-y-6 p-8">
        {restricted && (
          <Card>
            <p className="text-sm text-slate-500">
              Org-wide analytics are visible to admins and managers. Showing your recent query history instead.
            </p>
          </Card>
        )}

        {analytics && !restricted && (
          <>
            <div className="grid grid-cols-2 gap-4 md:grid-cols-5">
              <StatCard label="Documents" value={analytics.total_documents} />
              <StatCard label="Queries answered" value={analytics.total_queries} />
              <StatCard label="Avg. confidence" value={analytics.avg_confidence.toFixed(2)} />
              <StatCard label="Open knowledge gaps" value={analytics.open_knowledge_gaps} />
              <StatCard label="Open contradictions" value={analytics.open_contradictions} />
            </div>

            <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
              <Card>
                <h3 className="mb-4 font-display text-sm font-semibold text-slate-700">
                  Queries — last 7 days
                </h3>
                <ResponsiveContainer width="100%" height={220}>
                  <LineChart data={analytics.queries_last_7_days}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#EEF0F4" />
                    <XAxis dataKey="date" fontSize={11} stroke="#8993A6" />
                    <YAxis fontSize={11} stroke="#8993A6" allowDecimals={false} />
                    <Tooltip />
                    <Line type="monotone" dataKey="count" stroke="#3454D1" strokeWidth={2} dot={false} />
                  </LineChart>
                </ResponsiveContainer>
              </Card>

              <Card>
                <h3 className="mb-4 font-display text-sm font-semibold text-slate-700">
                  Avg. agent latency (ms)
                </h3>
                <ResponsiveContainer width="100%" height={220}>
                  <BarChart
                    data={Object.entries(analytics.top_agent_latency_ms).map(([name, ms]) => ({
                      name: name.replace("Agent", ""),
                      ms: Math.round(ms),
                    }))}
                  >
                    <CartesianGrid strokeDasharray="3 3" stroke="#EEF0F4" />
                    <XAxis dataKey="name" fontSize={11} stroke="#8993A6" />
                    <YAxis fontSize={11} stroke="#8993A6" />
                    <Tooltip />
                    <Bar dataKey="ms" fill="#3454D1" radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </Card>
            </div>
          </>
        )}

        {restricted && (
          <Card>
            <h3 className="mb-3 font-display text-sm font-semibold text-slate-700">Your recent queries</h3>
            <div className="space-y-2">
              {history.length === 0 && <p className="text-sm text-slate-400">No queries yet — try the Knowledge Search page.</p>}
              {history.map((q) => (
                <div key={q.id} className="rounded-md border border-slate-100 p-3 text-sm">
                  <div className="font-medium text-slate-800">{q.query_text}</div>
                  <div className="mt-1 line-clamp-2 text-slate-500">{q.answer}</div>
                </div>
              ))}
            </div>
          </Card>
        )}
      </div>
    </AppShell>
  );
}
