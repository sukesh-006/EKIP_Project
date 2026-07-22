"use client";

import { useEffect, useState } from "react";
import { Download, FileText } from "lucide-react";
import { AppShell } from "@/components/layout/AppShell";
import { TopBar } from "@/components/layout/TopBar";
import { Card } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { api } from "@/lib/api";

interface Report {
  id: string;
  report_type: string;
  title: string;
  created_at: string;
}

const REPORT_TYPES = ["executive", "department", "compliance", "audit"];

export default function ReportsPage() {
  const [reports, setReports] = useState<Report[]>([]);
  const [reportType, setReportType] = useState("executive");
  const [generating, setGenerating] = useState(false);

  const load = () => api.get("/api/reports").then(setReports).catch(() => {});

  useEffect(() => {
    load();
  }, []);

  const handleGenerate = async () => {
    setGenerating(true);
    try {
      await api.post("/api/reports/generate", { report_type: reportType });
      load();
    } finally {
      setGenerating(false);
    }
  };

  const handleDownload = async (id: string) => {
    try {
      const res = await api.get(`/api/reports/${id}/download`);
      window.open(res.url, "_blank");
    } catch {
      // presigned URL fetch failed — MinIO may be unreachable
    }
  };

  return (
    <AppShell>
      <TopBar title="Report Center" subtitle="Generate executive, department, compliance, and audit PDF reports." />
      <div className="mx-auto max-w-3xl space-y-6 p-8">
        <Card>
          <div className="flex items-end gap-3">
            <div>
              <label className="mb-1.5 block text-xs font-medium text-slate-600">Report type</label>
              <select
                value={reportType}
                onChange={(e) => setReportType(e.target.value)}
                className="rounded-md border border-slate-200 px-3 py-2 text-sm outline-none focus:border-accent"
              >
                {REPORT_TYPES.map((t) => (
                  <option key={t} value={t}>
                    {t[0].toUpperCase() + t.slice(1)}
                  </option>
                ))}
              </select>
            </div>
            <Button onClick={handleGenerate} disabled={generating}>
              <FileText size={15} />
              {generating ? "Generating…" : "Generate report"}
            </Button>
          </div>
        </Card>

        <Card>
          <h3 className="mb-3 font-display text-sm font-semibold text-slate-700">Reports ({reports.length})</h3>
          <div className="divide-y divide-slate-100">
            {reports.length === 0 && <p className="py-3 text-sm text-slate-400">No reports generated yet.</p>}
            {reports.map((r) => (
              <div key={r.id} className="flex items-center justify-between py-3">
                <div>
                  <div className="text-sm font-medium text-slate-800">{r.title}</div>
                  <div className="mt-0.5 text-xs text-slate-400">
                    {r.report_type} · {new Date(r.created_at).toLocaleString()}
                  </div>
                </div>
                <button
                  onClick={() => handleDownload(r.id)}
                  className="flex items-center gap-1 text-xs font-medium text-accent hover:underline"
                >
                  <Download size={13} /> Download
                </button>
              </div>
            ))}
          </div>
        </Card>
      </div>
    </AppShell>
  );
}
