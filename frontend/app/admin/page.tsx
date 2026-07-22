"use client";

import { useEffect, useState } from "react";
import { AppShell } from "@/components/layout/AppShell";
import { TopBar } from "@/components/layout/TopBar";
import { Card } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { AgentTrace, TraceItem } from "@/components/AgentTrace";
import { api } from "@/lib/api";

interface User {
  id: string;
  email: string;
  full_name: string;
  role: string;
  is_active: boolean;
}
interface AuditEntry {
  id: string;
  action: string;
  method: string;
  status_code: number;
  ip_address: string | null;
  created_at: string;
}

export default function AdminPage() {
  const [users, setUsers] = useState<User[]>([]);
  const [auditLogs, setAuditLogs] = useState<AuditEntry[]>([]);
  const [executions, setExecutions] = useState<TraceItem[]>([]);

  useEffect(() => {
    api.get("/api/admin/users").then(setUsers).catch(() => {});
    api.get("/api/admin/audit-logs").then(setAuditLogs).catch(() => {});
    api.get("/api/admin/agent-executions").then(setExecutions).catch(() => {});
  }, []);

  return (
    <AppShell>
      <TopBar title="Admin Panel" subtitle="Users, audit trail, and agent execution history for your organization." />
      <div className="space-y-6 p-8">
        <Card>
          <h3 className="mb-3 font-display text-sm font-semibold text-slate-700">Users ({users.length})</h3>
          <div className="divide-y divide-slate-100">
            {users.map((u) => (
              <div key={u.id} className="flex items-center justify-between py-2.5 text-sm">
                <div>
                  <span className="font-medium text-slate-800">{u.full_name}</span>{" "}
                  <span className="text-slate-400">— {u.email}</span>
                </div>
                <div className="flex items-center gap-2">
                  <Badge tone="accent">{u.role}</Badge>
                  {!u.is_active && <Badge tone="danger">inactive</Badge>}
                </div>
              </div>
            ))}
          </div>
        </Card>

        <Card>
          <h3 className="mb-3 font-display text-sm font-semibold text-slate-700">Recent agent executions</h3>
          <AgentTrace trace={executions} />
          {executions.length === 0 && <p className="text-sm text-slate-400">No agent activity yet.</p>}
        </Card>

        <Card>
          <h3 className="mb-3 font-display text-sm font-semibold text-slate-700">Audit log</h3>
          <div className="max-h-96 overflow-y-auto scrollbar-thin">
            <table className="w-full text-left text-xs">
              <thead className="sticky top-0 bg-white text-slate-400">
                <tr>
                  <th className="pb-2 font-medium">Action</th>
                  <th className="pb-2 font-medium">Status</th>
                  <th className="pb-2 font-medium">IP</th>
                  <th className="pb-2 font-medium">Time</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {auditLogs.map((log) => (
                  <tr key={log.id}>
                    <td className="py-2 font-mono text-slate-600">{log.action}</td>
                    <td className="py-2">
                      <Badge tone={log.status_code < 400 ? "success" : "danger"}>{log.status_code}</Badge>
                    </td>
                    <td className="py-2 text-slate-400">{log.ip_address || "—"}</td>
                    <td className="py-2 text-slate-400">{new Date(log.created_at).toLocaleString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
            {auditLogs.length === 0 && <p className="py-4 text-sm text-slate-400">No audit entries yet.</p>}
          </div>
        </Card>
      </div>
    </AppShell>
  );
}
