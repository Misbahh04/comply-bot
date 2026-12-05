import { useRef, useState } from "react";
import { FileText, Loader2, Trash2, Upload } from "lucide-react";
import { deleteDocument, uploadPolicyPdf } from "../api/client";
import type { DocumentMetadata } from "../types/compliance";

interface Props {
  documents: DocumentMetadata[];
  onRefresh: () => Promise<void>;
}

export default function PolicyUploadPanel({ documents, onRefresh }: Props) {
  const fileInputRef = useRef<HTMLInputElement>(null);
  const [uploading, setUploading] = useState(false);
  const [deletingId, setDeletingId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function handleFiles(files: FileList | null) {
    if (!files || files.length === 0) return;
    setError(null);
    setUploading(true);
    try {
      for (const file of Array.from(files)) {
        await uploadPolicyPdf(file);
      }
      await onRefresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Upload failed");
    } finally {
      setUploading(false);
      if (fileInputRef.current) fileInputRef.current.value = "";
    }
  }

  async function handleDelete(docId: string) {
    setError(null);
    setDeletingId(docId);
    try {
      await deleteDocument(docId);
      await onRefresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Delete failed");
    } finally {
      setDeletingId(null);
    }
  }

  return (
    <aside className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm flex flex-col gap-4">
      <div>
        <h2 className="text-sm font-semibold text-slate-900">Policy Library</h2>
        <p className="text-xs text-slate-500 mt-0.5">
          Upload company policy PDFs to index them for compliance checks.
        </p>
      </div>

      <button
        type="button"
        disabled={uploading}
        onClick={() => fileInputRef.current?.click()}
        className="w-full border-2 border-dashed border-slate-300 hover:border-indigo-400 hover:bg-indigo-50/40 transition rounded-lg p-4 flex flex-col items-center justify-center gap-1.5 text-center cursor-pointer disabled:opacity-60"
      >
        {uploading ? (
          <Loader2 className="w-5 h-5 text-indigo-600 animate-spin" />
        ) : (
          <Upload className="w-5 h-5 text-indigo-600" />
        )}
        <span className="text-xs font-medium text-slate-700">
          {uploading ? "Processing & indexing PDF..." : "Click to upload Policy PDF(s)"}
        </span>
        <span className="text-[11px] text-slate-400">PDF files only</span>
      </button>

      <input
        ref={fileInputRef}
        type="file"
        accept=".pdf,application/pdf"
        multiple
        className="hidden"
        onChange={(e) => handleFiles(e.target.files)}
      />

      {error && (
        <div className="text-xs text-rose-700 bg-rose-50 border border-rose-200 rounded-lg px-3 py-2">
          {error}
        </div>
      )}

      <div className="space-y-2 max-h-[420px] overflow-y-auto pr-1">
        {documents.length === 0 ? (
          <p className="text-xs text-slate-400 text-center py-6">
            No policy documents uploaded yet.
          </p>
        ) : (
          documents.map((doc) => (
            <div
              key={doc.doc_id}
              className="flex items-start justify-between gap-2 p-2.5 rounded-lg border border-slate-200 bg-slate-50/60"
            >
              <div className="flex items-start gap-2 min-w-0">
                <FileText className="w-4 h-4 text-indigo-600 shrink-0 mt-0.5" />
                <div className="min-w-0">
                  <p className="text-xs font-medium text-slate-800 truncate" title={doc.filename}>
                    {doc.filename}
                  </p>
                  <p className="text-[11px] text-slate-500">
                    {doc.page_count} pages · {doc.chunk_count} clauses
                  </p>
                </div>
              </div>
              <button
                type="button"
                onClick={() => handleDelete(doc.doc_id)}
                disabled={deletingId === doc.doc_id}
                title="Remove policy"
                className="text-slate-400 hover:text-rose-600 p-1 rounded cursor-pointer disabled:opacity-50"
              >
                {deletingId === doc.doc_id ? (
                  <Loader2 className="w-3.5 h-3.5 animate-spin" />
                ) : (
                  <Trash2 className="w-3.5 h-3.5" />
                )}
              </button>
            </div>
          ))
        )}
      </div>
    </aside>
  );
}
