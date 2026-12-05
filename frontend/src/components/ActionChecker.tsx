import { useState } from "react";
import { Loader2, ShieldAlert } from "lucide-react";
import { checkCompliance } from "../api/client";
import type { ComplianceVerdict } from "../types/compliance";
import VerdictCard from "./VerdictCard";

interface Props {
  hasDocuments: boolean;
}

export default function ActionChecker({ hasDocuments }: Props) {
  const [proposedAction, setProposedAction] = useState("");
  const [department, setDepartment] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [verdict, setVerdict] = useState<ComplianceVerdict | null>(null);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!proposedAction.trim()) return;
    setError(null);
    setLoading(true);
    try {
      const result = await checkCompliance({
        proposed_action: proposedAction.trim(),
        department: department.trim() || undefined,
      });
      setVerdict(result);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Compliance check failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="space-y-4">
      <form
        onSubmit={handleSubmit}
        className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-4"
      >
        <div>
          <label className="block text-xs font-semibold text-slate-700 mb-1.5">
            Proposed Employee Action
          </label>
          <textarea
            rows={4}
            value={proposedAction}
            onChange={(e) => setProposedAction(e.target.value)}
            placeholder="e.g., I want to work remotely from another country for 3 weeks using my company laptop and personal Wi-Fi."
            className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-800 placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-indigo-500"
          />
        </div>

        <div className="flex flex-col sm:flex-row sm:items-end gap-3 justify-between">
          <div className="sm:w-64">
            <label className="block text-xs font-semibold text-slate-700 mb-1">
              Department (optional)
            </label>
            <input
              type="text"
              value={department}
              onChange={(e) => setDepartment(e.target.value)}
              placeholder="e.g., Engineering, Sales"
              className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-800 placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-indigo-500"
            />
          </div>

          <button
            type="submit"
            disabled={loading || !hasDocuments || proposedAction.trim().length < 5}
            className="inline-flex items-center justify-center gap-2 px-4 py-2.5 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-medium transition cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {loading ? (
              <>
                <Loader2 className="w-4 h-4 animate-spin" />
                <span>Evaluating...</span>
              </>
            ) : (
              <>
                <ShieldAlert className="w-4 h-4" />
                <span>Verify Compliance</span>
              </>
            )}
          </button>
        </div>

        {!hasDocuments && (
          <p className="text-xs text-amber-700 bg-amber-50 border border-amber-200 rounded-lg px-3 py-2">
            Upload at least one company policy PDF in the Policy Library to run compliance checks.
          </p>
        )}

        {error && (
          <div className="text-xs text-rose-700 bg-rose-50 border border-rose-200 rounded-lg px-3 py-2">
            {error}
          </div>
        )}
      </form>

      {verdict && <VerdictCard verdict={verdict} />}
    </div>
  );
}
