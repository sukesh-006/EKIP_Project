"use client";

import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { api, setStoredUser, setToken } from "@/lib/api";
import { Button } from "@/components/ui/Button";

export default function RegisterPage() {
  const router = useRouter();
  const [form, setForm] = useState({
    org_name: "",
    industry: "",
    admin_full_name: "",
    admin_email: "",
    admin_password: "",
  });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const update = (key: string) => (e: React.ChangeEvent<HTMLInputElement>) =>
    setForm((f) => ({ ...f, [key]: e.target.value }));

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const data = await api.post("/api/auth/register-organization", form);
      setToken(data.access_token);
      setStoredUser(data.user);
      router.push("/dashboard");
    } catch (err: any) {
      setError(err.message || "Registration failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-ink-950 px-4 py-10">
      <div className="w-full max-w-sm">
        <div className="mb-8 flex items-center gap-2">
          <div className="flex h-9 w-9 items-center justify-center rounded-md bg-accent font-display text-sm font-bold text-white">
            EK
          </div>
          <div>
            <div className="font-display text-base font-semibold text-white">EKIP</div>
            <div className="text-xs text-slate-400">Enterprise Knowledge Intelligence</div>
          </div>
        </div>

        <div className="rounded-card bg-white p-7 shadow-card">
          <h1 className="font-display text-lg font-semibold text-slate-900">Register your organization</h1>
          <p className="mt-1 text-sm text-slate-500">Creates your org and your admin account.</p>

          <form onSubmit={handleSubmit} className="mt-6 space-y-3.5">
            <Field label="Organization name" value={form.org_name} onChange={update("org_name")} required />
            <Field label="Industry" value={form.industry} onChange={update("industry")} />
            <Field label="Your full name" value={form.admin_full_name} onChange={update("admin_full_name")} required />
            <Field label="Work email" type="email" value={form.admin_email} onChange={update("admin_email")} required />
            <Field
              label="Password (min 8 characters)"
              type="password"
              value={form.admin_password}
              onChange={update("admin_password")}
              required
              minLength={8}
            />

            {error && <p className="text-sm text-danger">{error}</p>}

            <Button type="submit" disabled={loading} className="w-full">
              {loading ? "Creating…" : "Create organization"}
            </Button>
          </form>
        </div>

        <p className="mt-5 text-center text-sm text-slate-400">
          Already registered?{" "}
          <Link href="/login" className="font-medium text-white underline underline-offset-2">
            Sign in
          </Link>
        </p>
      </div>
    </div>
  );
}

function Field({
  label,
  ...props
}: { label: string } & React.InputHTMLAttributes<HTMLInputElement>) {
  return (
    <div>
      <label className="mb-1.5 block text-xs font-medium text-slate-600">{label}</label>
      <input
        className="w-full rounded-md border border-slate-200 px-3 py-2 text-sm outline-none focus:border-accent focus:ring-1 focus:ring-accent"
        {...props}
      />
    </div>
  );
}
