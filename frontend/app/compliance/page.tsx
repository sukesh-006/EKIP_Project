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
interface Finding {
  clause: string;
  issue: string;
  severity: string;
  recommendation: string;
}

const SEVERITY_TONE: Record<string, "success" | "warning" | "danger"> = {
  low: "success",
  medium: "warning",
  high: "danger",
};

export default function CompliancePage() {
  const [documents, setDocuments] = useState<DocOption[]>([]);
  const [policyId, setPolicyId] = useState("");
  const [regulationId, setRegulationId] = useState("");
  const [findings, setFindings] = useState<Finding[] | null>(null);
  const [overallStatus, setOverallStatus] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    api.get("/api/documents").then(setDocuments).catch(() => {});
  }, []);

  const handleCheck = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError("");
    setFindings(null);
    try {
      const res = await api.post("/api/ai/compliance/check", {
        policy_document_id: policyId,
        regulation_document_id: regulationId,
      });
      setFindings(res.findings);
      setOverallStatus(res.overall_status);
    } catch (err: any) {
      setError(err.message || "Compliance check failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <AppShell>
      <TopBar title="Compliance Center" subtitle="Check a policy document against a reference regulation or standard." />
      <div className="mx-auto max-w-3xl space-y-6 p-8">
        <Card>
          <form onSubmit={handleCheck} className="space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <Select label="Policy document" value={policyId} onChange={setPolicyId} documents={documents} />
              <Select label="Regulation / standard document" value={regulationId} onChange={setRegulationId} documents={documents} />
            </div>
            <Button type="submit" disabled={loading || !policyId || !regulationId}>
              {loading ? "Checking…" : "Run compliance check"}
            </Button>
          </form>
          {error && <p className="mt-3 text-sm text-danger">{error}</p>}
        </Card>

        {findings && (
          <Card>
            <div className="mb-4 flex items-center justify-between">
              <h3 className="font-display text-sm font-semibold text-slate-700">Findings</h3>
              <Badge tone={overallStatus === "compliant" ? "success" : overallStatus === "non_compliant" ? "danger" : "warning"}>
                {overallStatus.replace("_", " ")}
              </Badge>
            </div>
            <div className="space-y-3">
              {findings.length === 0 && <p className="text-sm text-slate-400">No issues found.</p>}
              {findings.map((f, i) => (
                <div key={i} className="rounded-md border border-slate-100 p-3">
                  <div className="mb-1 flex items-center justify-between">
                    <span className="text-sm font-medium text-slate-800">{f.clause}</span>
                    <Badge tone={SEVERITY_TONE[f.severity] || "neutral"}>{f.severity}</Badge>
                  </div>
                  <p className="text-sm text-slate-600">{f.issue}</p>
                  <p className="mt-1 text-xs text-slate-400">Recommendation: {f.recommendation}</p>
                </div>
              ))}
            </div>
          </Card>
        )}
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
