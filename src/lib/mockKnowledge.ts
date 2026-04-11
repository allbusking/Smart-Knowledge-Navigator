import type { ChatMessage, Source, UploadedDocument } from "@/types/knowledge";

export const demoDocuments: UploadedDocument[] = [
  { id: "d1", filename: "company-policy.pdf", type: "pdf", size: 2400000, pages: 45, chunks: 128, status: "ready", uploadedAt: new Date(Date.now() - 86400000) },
  { id: "d2", filename: "vendor-agreement.txt", type: "txt", size: 890000, chunks: 34, status: "ready", uploadedAt: new Date(Date.now() - 43200000) },
  { id: "d3", filename: "faq-page.html", type: "html", size: 156000, chunks: 18, status: "ready", uploadedAt: new Date(Date.now() - 3600000) },
];

export const demoSources: Source[] = [
  { id: "s1", filename: "company-policy.pdf", page: 12, section: "Refund Policy", snippet: "All refunds must be processed within 30 business days of the request...", relevanceScore: 0.94, type: "pdf" },
  { id: "s2", filename: "vendor-agreement.txt", page: 8, section: "Section 4.2", snippet: "The cancellation period extends to 60 days from the date of contract signing...", relevanceScore: 0.87, type: "txt" },
  { id: "s3", filename: "faq-page.html", section: "Returns", snippet: "Customers may return products within 14 days of delivery for a full refund.", relevanceScore: 0.79, type: "html" },
];

export const demoAgentSteps: NonNullable<ChatMessage["agentSteps"]> = [
  { agent: "Planning Agent", status: "done", detail: "Identified comparison query type", duration: 120 },
  { agent: "Decomposition Agent", status: "done", detail: "Split into 2 sub-queries: refund + cancellation", duration: 85 },
  { agent: "Retrieval Agent", status: "done", detail: "Hybrid search: 12 chunks retrieved (vector + BM25)", duration: 340 },
  { agent: "Re-Ranker", status: "done", detail: "Re-ranked by feedback score and recency", duration: 95 },
  { agent: "Synthesis Agent", status: "done", detail: "Multi-hop reasoning across 3 documents", duration: 520 },
  { agent: "Validation", status: "done", detail: "Confidence: 92% - 1 contradiction flagged", duration: 110 },
];

export const demoAnswer = (query: string): Partial<ChatMessage> => ({
  content: `Based on my analysis of your uploaded documents, here's what I found:\n\n**Key Findings:**\n\n1. **Refund Policy** (company-policy.pdf, p.12): Refunds are processed within 30 business days.\n\n2. **Cancellation Terms** (vendor-agreement.txt, p.8): A 60-day cancellation window exists from contract signing.\n\n3. **Customer Returns** (faq-page.html): Products can be returned within 14 days for a full refund.\n\n⚠️ **Contradiction Detected:** The refund timeline in company-policy.pdf (30 days) conflicts with the FAQ page stating immediate processing.\n\n**Suggested follow-up:** "What are the exceptions to the refund policy?"`,
  sources: demoSources,
  confidenceScore: 0.92,
  coverageInfo: "Answer based on 3/5 relevant documents",
  contradictions: ["Refund timeline: company-policy.pdf says 30 days, faq-page.html implies immediate"],
  agentSteps: demoAgentSteps,
});
