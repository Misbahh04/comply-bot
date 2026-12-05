import { useState } from "react";
import { Loader2, MessageSquare } from "lucide-react";
import { askPolicyQuestion } from "../api/client";
import type { PolicyQuestionResponse } from "../types/compliance";
import EvidenceDrawer from "./EvidenceDrawer";

interface Props {
  hasDocuments: boolean;
}

export default function PolicyQA({ hasDocuments }: Props) {
  const [question, setQuestion] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [response, setResponse] = useState<PolicyQuestionResponse | null>(null);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!question.trim()) return;
    setError(null);
    setLoading(true);
    try {
      const res = await askPolicyQuestion({ question: question.trim() });
      setResponse(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to answer question");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="space-y-4">
      <form
        onSubmit={handleSubmit}
        className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-3"
      >
        <label className="block text-xs font-semibold text-slate-700">
          Ask a Policy Question
        </label>
        <div className="flex gap-2">
          <input
            type="text"
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="e.g., What is the maximum meal reimbursement limit during business travel?"
            className="flex-1 rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-800 placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-indigo-500"
          />
          <button
            type="submit"
            disabled={loading || !hasDocuments || question.trim().length < 3}
            className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-medium transition cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {loading ? (
              <Loader2 className="w-4 h-4 animate-spin" />
            ) : (
              <MessageSquare className="w-4 h-4" />
            )}
            <span>Ask</span>
          </button>
        </div>

        {error && (
          <div className="text-xs text-rose-700 bg-rose-50 border border-rose-200 rounded-lg px-3 py-2">
            {error}
          </div>
        )}
      </form>

      {response && (
        <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-3">
          <h3 className="text-xs font-semibold uppercase tracking-wide text-slate-500">
            Policy Answer
          </h3>
          <p className="text-sm text-slate-800 leading-relaxed whitespace-pre-line">
            {response.answer}
          </p>
          {response.warnings.length > 0 && (
            <div className="rounded-lg border border-amber-200 bg-amber-50 p-3 text-xs text-amber-800">
              {response.warnings.join(" ")}
            </div>
          )}
          <EvidenceDrawer evidence={response.evidence} />
        </div>
      )}
    </div>
  );
}
