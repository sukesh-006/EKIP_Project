"use client";

import { useEffect, useRef, useState } from "react";
import { UploadCloud } from "lucide-react";
import { AppShell } from "@/components/layout/AppShell";
import { TopBar } from "@/components/layout/TopBar";
import { Card } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { Badge } from "@/components/ui/Badge";
import { api } from "@/lib/api";

interface DocumentItem {
  id: string;
  filename: string;
  file_type: string;
  category: string | null;
  status: string;
  created_at: string;
}

const STATUS_TONE: Record<string, "success" | "warning" | "danger"> = {
  indexed: "success",
  processing: "warning",
  failed: "danger",
};

export default function UploadPage() {
  const [documents, setDocuments] = useState<DocumentItem[]>([]);
  const [category, setCategory] = useState("");
  const [uploading, setUploading] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const fileInputRef = useRef<HTMLInputElement>(null);

  const loadDocuments = () => api.get("/api/documents").then(setDocuments).catch(() => {});

  useEffect(() => {
    loadDocuments();
  }, []);

  const handleUpload = async (file: File) => {
    setUploading(true);
    setError("");
    setMessage("");
    const formData = new FormData();
    formData.append("file", file);
    if (category) formData.append("category", category);

    try {
      const res = await api.post("/api/documents/upload", formData);
      setMessage(`${res.message} (${res.chunks_created} chunks indexed)`);
      loadDocuments();
    } catch (err: any) {
      setError(err.message || "Upload failed");
    } finally {
      setUploading(false);
      if (fileInputRef.current) fileInputRef.current.value = "";
    }
  };

  const handleDelete = async (id: string) => {
    await api.del(`/api/documents/${id}`).catch(() => {});
    loadDocuments();
  };

  return (
    <AppShell>
      <TopBar title="Document Upload" subtitle="PDF, DOCX, PPTX, and XLSX are parsed, chunked, and indexed automatically." />
      <div className="space-y-6 p-8">
        <Card>
          <div
            className="flex flex-col items-center justify-center gap-3 rounded-md border-2 border-dashed border-slate-200 py-10 text-center"
            onDragOver={(e) => e.preventDefault()}
            onDrop={(e) => {
              e.preventDefault();
              const file = e.dataTransfer.files?.[0];
              if (file) handleUpload(file);
            }}
          >
            <UploadCloud size={28} className="text-slate-300" />
            <p className="text-sm text-slate-500">Drag & drop a file, or</p>
            <input
              ref={fileInputRef}
              type="file"
              accept=".pdf,.docx,.pptx,.xlsx"
              className="hidden"
              id="file-upload"
              onChange={(e) => {
                const file = e.target.files?.[0];
                if (file) handleUpload(file);
              }}
            />
            <div className="flex items-center gap-2">
              <input
                type="text"
                placeholder="Category (optional)"
                value={category}
                onChange={(e) => setCategory(e.target.value)}
                className="rounded-md border border-slate-200 px-3 py-1.5 text-sm outline-none focus:border-accent"
              />
              <Button
                type="button"
                variant="secondary"
                disabled={uploading}
                onClick={() => fileInputRef.current?.click()}
              >
                {uploading ? "Uploading…" : "Browse files"}
              </Button>
            </div>
          </div>
          {message && <p className="mt-3 text-sm text-success">{message}</p>}
          {error && <p className="mt-3 text-sm text-danger">{error}</p>}
        </Card>

        <Card>
          <h3 className="mb-3 font-display text-sm font-semibold text-slate-700">Documents ({documents.length})</h3>
          <div className="divide-y divide-slate-100">
            {documents.map((doc) => (
              <div key={doc.id} className="flex items-center justify-between py-3">
                <div>
                  <div className="text-sm font-medium text-slate-800">{doc.filename}</div>
                  <div className="mt-0.5 text-xs text-slate-400">
                    {doc.file_type.toUpperCase()} {doc.category ? `· ${doc.category}` : ""} ·{" "}
                    {new Date(doc.created_at).toLocaleDateString()}
                  </div>
                </div>
                <div className="flex items-center gap-3">
                  <Badge tone={STATUS_TONE[doc.status] || "neutral"}>{doc.status}</Badge>
                  <button
                    onClick={() => handleDelete(doc.id)}
                    className="text-xs text-slate-400 hover:text-danger"
                  >
                    Delete
                  </button>
                </div>
              </div>
            ))}
            {documents.length === 0 && <p className="py-4 text-sm text-slate-400">No documents uploaded yet.</p>}
          </div>
        </Card>
      </div>
    </AppShell>
  );
}
