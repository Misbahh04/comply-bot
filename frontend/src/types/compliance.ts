export type ComplianceClassification =
  | "COMPLIANT"
  | "NON-COMPLIANT"
  | "REQUIRES APPROVAL"
  | "INSUFFICIENT_EVIDENCE";

export interface DocumentMetadata {
  doc_id: string;
  filename: string;
  page_count: number;
  chunk_count: number;
  sections: string[];
  uploaded_at: string;
  status: string;
}

export interface EvidenceItem {
  doc_id: string;
  doc_name: string;
  page_number: number;
  section_heading: string;
  clause_ref?: string | null;
  excerpt: string;
  relevance_score: number;
}

export interface ComplianceVerdict {
  classification: ComplianceClassification;
  explanation: string;
  evidence: EvidenceItem[];
  recommended_next_steps: string[];
  warnings: string[];
  conflicts_detected: string[];
  requires_human_review: boolean;
}

export interface PolicyQuestionResponse {
  answer: string;
  evidence: EvidenceItem[];
  warnings: string[];
}
