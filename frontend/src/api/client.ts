import type {
  ComplianceVerdict,
  DocumentMetadata,
  PolicyQuestionResponse,
} from "../types/compliance";

const API_BASE = "/api";

async function handleResponse<T>(res: Response): Promise<T> {
  if (!res.ok) {
    let detail = `Request failed (${res.status})`;
    try {
      const data = await res.json();
      if (data?.detail) detail = data.detail;
    } catch {
      // ignore non-JSON error body
    }
    throw new Error(detail);
  }
  return res.json() as Promise<T>;
}

export async function listDocuments(): Promise<DocumentMetadata[]> {
  const res = await fetch(`${API_BASE}/documents`);
  const data = await handleResponse<{ documents: DocumentMetadata[] }>(res);
  return data.documents;
}

export async function uploadPolicyPdf(file: File): Promise<DocumentMetadata> {
  const form = new FormData();
  form.append("file", file);
  const res = await fetch(`${API_BASE}/documents/upload`, {
    method: "POST",
    body: form,
  });
  return handleResponse<DocumentMetadata>(res);
}

export async function deleteDocument(docId: string): Promise<void> {
  const res = await fetch(`${API_BASE}/documents/${docId}`, {
    method: "DELETE",
  });
  if (!res.ok) {
    throw new Error(`Failed to delete document (${res.status})`);
  }
}

export async function checkCompliance(payload: {
  proposed_action: string;
  department?: string;
  doc_ids?: string[];
}): Promise<ComplianceVerdict> {
  const res = await fetch(`${API_BASE}/compliance/check`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  return handleResponse<ComplianceVerdict>(res);
}

export async function askPolicyQuestion(payload: {
  question: string;
  doc_ids?: string[];
}): Promise<PolicyQuestionResponse> {
  const res = await fetch(`${API_BASE}/compliance/ask`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  return handleResponse<PolicyQuestionResponse>(res);
}
