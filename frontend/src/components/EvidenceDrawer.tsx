import { BookOpen } from "lucide-react";
import type { EvidenceItem } from "../types/compliance";

interface Props {
  evidence: EvidenceItem[];
}

export default function EvidenceDrawer({ evidence }: Props) {
  if (evidence.length === 0) {
    return null;
  }

  return (
    <div className="mt-4 space-y-2.5">
      <div className="flex items-center gap-1.5 text-xs font-semibold uppercase tracking-wide text-slate-500">
        <BookOpen className="w-3.5 h-3.5" />
        <span>Supporting Policy Evidence ({evidence.length})</span>
      </div>
      <div className="space-y-2">
        {evidence.map((item, idx) => (
          <div
            key={`${item.doc_id}-${item.page_number}-${idx}`}
            className="rounded-lg border border-slate-200 bg-slate-50 p-3 text-xs"
          >
            <div className="flex flex-wrap items-center justify-between gap-2 mb-1.5">
              <div className="font-medium text-slate-800">
                {item.doc_name}{" "}
                <span className="text-slate-500 font-normal">
                  · Page {item.page_number} · {item.section_heading}
                  {item.clause_ref ? ` (Clause ${item.clause_ref})` : ""}
                </span>
              </div>
              <span className="px-2 py-0.5 rounded-full bg-indigo-50 text-indigo-700 border border-indigo-200 font-medium text-[11px]">
                {(item.relevance_score * 100).toFixed(0)}% match
              </span>
            </div>
            <p className="text-slate-700 leading-relaxed whitespace-pre-line">
              {item.excerpt}
            </p>
          </div>
        ))}
      </div>
    </div>
  );
}
