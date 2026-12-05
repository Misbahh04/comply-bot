import {
  AlertTriangle,
  CheckCircle2,
  Clock,
  HelpCircle,
  XCircle,
} from "lucide-react";
import type {
  ComplianceClassification,
  ComplianceVerdict,
} from "../types/compliance";
import EvidenceDrawer from "./EvidenceDrawer";

interface Props {
  verdict: ComplianceVerdict;
}

const BADGE_STYLES: Record<
  ComplianceClassification,
  { bg: string; text: string; border: string; icon: typeof CheckCircle2 }
> = {
  COMPLIANT: {
    bg: "bg-emerald-50",
    text: "text-emerald-800",
    border: "border-emerald-200",
    icon: CheckCircle2,
  },
  "NON-COMPLIANT": {
    bg: "bg-rose-50",
    text: "text-rose-800",
    border: "border-rose-200",
    icon: XCircle,
  },
  "REQUIRES APPROVAL": {
    bg: "bg-amber-50",
    text: "text-amber-800",
    border: "border-amber-200",
    icon: Clock,
  },
  INSUFFICIENT_EVIDENCE: {
    bg: "bg-slate-100",
    text: "text-slate-800",
    border: "border-slate-300",
    icon: HelpCircle,
  },
};

export default function VerdictCard({ verdict }: Props) {
  const style = BADGE_STYLES[verdict.classification];
  const Icon = style.icon;

  return (
    <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-4">
      <div
        className={`flex items-center justify-between gap-3 px-4 py-3 rounded-lg border ${style.bg} ${style.border}`}
      >
        <div className="flex items-center gap-2.5">
          <Icon className={`w-5 h-5 ${style.text}`} />
          <span className={`text-sm font-bold tracking-wide ${style.text}`}>
            {verdict.classification}
          </span>
        </div>
        {verdict.requires_human_review && (
          <span className="text-[11px] font-medium px-2.5 py-0.5 rounded-full bg-white/80 text-slate-700 border border-slate-300">
            Human Review Recommended
          </span>
        )}
      </div>

      <div>
        <h3 className="text-xs font-semibold uppercase tracking-wide text-slate-500 mb-1">
          Assessment Explanation
        </h3>
        <p className="text-sm text-slate-800 leading-relaxed">{verdict.explanation}</p>
      </div>

      {verdict.conflicts_detected.length > 0 && (
        <div className="rounded-lg border border-amber-300 bg-amber-50 p-3 text-xs text-amber-900 space-y-1">
          <div className="flex items-center gap-1.5 font-semibold">
            <AlertTriangle className="w-4 h-4" />
            <span>Policy Conflicts Detected</span>
          </div>
          <ul className="list-disc list-inside space-y-0.5">
            {verdict.conflicts_detected.map((c, i) => (
              <li key={i}>{c}</li>
            ))}
          </ul>
        </div>
      )}

      {verdict.warnings.length > 0 && (
        <div className="rounded-lg border border-slate-200 bg-slate-50 p-3 text-xs text-slate-700 space-y-1">
          <p className="font-semibold text-slate-800">Warnings</p>
          <ul className="list-disc list-inside space-y-0.5">
            {verdict.warnings.map((w, i) => (
              <li key={i}>{w}</li>
            ))}
          </ul>
        </div>
      )}

      {verdict.recommended_next_steps.length > 0 && (
        <div>
          <h3 className="text-xs font-semibold uppercase tracking-wide text-slate-500 mb-1.5">
            Recommended Next Steps
          </h3>
          <ul className="list-disc list-inside text-sm text-slate-700 space-y-1">
            {verdict.recommended_next_steps.map((step, i) => (
              <li key={i}>{step}</li>
            ))}
          </ul>
        </div>
      )}

      <EvidenceDrawer evidence={verdict.evidence} />
    </div>
  );
}
