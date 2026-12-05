import { useCallback, useEffect, useState } from "react";
import { MessageSquare, ShieldCheck, ShieldAlert } from "lucide-react";
import { listDocuments } from "./api/client";
import ActionChecker from "./components/ActionChecker";
import PolicyQA from "./components/PolicyQA";
import PolicyUploadPanel from "./components/PolicyUploadPanel";
import type { DocumentMetadata } from "./types/compliance";

type ActiveTab = "check" | "qa";

export default function App() {
  const [documents, setDocuments] = useState<DocumentMetadata[]>([]);
  const [activeTab, setActiveTab] = useState<ActiveTab>("check");

  const refreshDocuments = useCallback(async () => {
    try {
      const docs = await listDocuments();
      setDocuments(docs);
    } catch {
      // Backend may not be running yet during initial load
    }
  }, []);

  useEffect(() => {
    refreshDocuments();
  }, [refreshDocuments]);

  return (
    <div className="min-h-screen flex flex-col bg-slate-50">
      <header className="bg-white border-b border-slate-200 px-6 py-4 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="p-2 rounded-lg bg-indigo-600 text-white">
            <ShieldCheck className="w-5 h-5" />
          </div>
          <div>
            <h1 className="text-lg font-semibold text-slate-900">ComplyBot</h1>
            <p className="text-xs text-slate-500">
              AI-Powered Company Policy Compliance Assistant
            </p>
          </div>
        </div>
        <span className="text-xs font-medium px-2.5 py-1 rounded-full bg-indigo-50 text-indigo-700 border border-indigo-200">
          {documents.length} {documents.length === 1 ? "Policy" : "Policies"} Indexed
        </span>
      </header>

      <main className="flex-1 max-w-6xl w-full mx-auto p-6 grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
        <div className="lg:col-span-4">
          <PolicyUploadPanel documents={documents} onRefresh={refreshDocuments} />
        </div>

        <div className="lg:col-span-8 space-y-4">
          <div className="inline-flex rounded-lg bg-slate-200/70 p-1">
            <button
              type="button"
              onClick={() => setActiveTab("check")}
              className={`inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-md text-xs font-medium transition cursor-pointer ${
                activeTab === "check"
                  ? "bg-white text-slate-900 shadow-sm"
                  : "text-slate-600 hover:text-slate-900"
              }`}
            >
              <ShieldAlert className="w-3.5 h-3.5" />
              <span>Verify Proposed Action</span>
            </button>
            <button
              type="button"
              onClick={() => setActiveTab("qa")}
              className={`inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-md text-xs font-medium transition cursor-pointer ${
                activeTab === "qa"
                  ? "bg-white text-slate-900 shadow-sm"
                  : "text-slate-600 hover:text-slate-900"
              }`}
            >
              <MessageSquare className="w-3.5 h-3.5" />
              <span>Ask Policy Question</span>
            </button>
          </div>

          {activeTab === "check" ? (
            <ActionChecker hasDocuments={documents.length > 0} />
          ) : (
            <PolicyQA hasDocuments={documents.length > 0} />
          )}
        </div>
      </main>
    </div>
  );
}
