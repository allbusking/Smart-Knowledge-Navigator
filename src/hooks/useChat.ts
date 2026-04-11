import { useState, useCallback } from "react";
import { ChatMessage, ChatSession, AgentStep, Source } from "@/types/knowledge";

const generateId = () => Math.random().toString(36).substring(2, 10);

const mockSources: Source[] = [
  { id: "s1", filename: "company-policy.pdf", page: 12, section: "Refund Policy", snippet: "All refunds must be processed within 30 business days of the request...", relevanceScore: 0.94, type: "pdf" },
  { id: "s2", filename: "vendor-agreement.docx", page: 8, section: "Section 4.2", snippet: "The cancellation period extends to 60 days from the date of contract signing...", relevanceScore: 0.87, type: "docx" },
  { id: "s3", filename: "faq-page.html", section: "Returns", snippet: "Customers may return products within 14 days of delivery for a full refund.", relevanceScore: 0.79, type: "html" },
];

const mockAgentSteps: AgentStep[] = [
  { agent: "Planning Agent", status: "done", detail: "Identified comparison query type", duration: 120 },
  { agent: "Decomposition Agent", status: "done", detail: "Split into 2 sub-queries: refund + cancellation", duration: 85 },
  { agent: "Retrieval Agent", status: "done", detail: "Hybrid search: 12 chunks retrieved (vector + BM25)", duration: 340 },
  { agent: "Re-Ranker", status: "done", detail: "Re-ranked by feedback score and recency", duration: 95 },
  { agent: "Synthesis Agent", status: "done", detail: "Multi-hop reasoning across 3 documents", duration: 520 },
  { agent: "Validation", status: "done", detail: "Confidence: 92% — 1 contradiction flagged", duration: 110 },
];

const simulateResponse = (query: string): Partial<ChatMessage> => ({
  content: `Based on my analysis of your uploaded documents, here's what I found:\n\n**Key Findings:**\n\n1. **Refund Policy** (company-policy.pdf, p.12): Refunds are processed within 30 business days.\n\n2. **Cancellation Terms** (vendor-agreement.docx, p.8): A 60-day cancellation window exists from contract signing.\n\n3. **Customer Returns** (faq-page.html): Products can be returned within 14 days for a full refund.\n\n⚠️ **Contradiction Detected:** The refund timeline in company-policy.pdf (30 days) conflicts with the FAQ page stating immediate processing.\n\n**Suggested follow-up:** "What are the exceptions to the refund policy?"`,
  sources: mockSources,
  confidenceScore: 0.92,
  coverageInfo: "Answer based on 3/5 relevant documents",
  contradictions: ["Refund timeline: company-policy.pdf says 30 days, faq-page.html implies immediate"],
  agentSteps: mockAgentSteps,
});

export function useChat() {
  const [sessions, setSessions] = useState<ChatSession[]>([
    { id: "default", title: "New Chat", messages: [], createdAt: new Date() },
  ]);
  const [activeSessionId, setActiveSessionId] = useState("default");
  const [isLoading, setIsLoading] = useState(false);

  const activeSession = sessions.find((s) => s.id === activeSessionId) || sessions[0];

  const sendMessage = useCallback(async (content: string, mode: "summary" | "detailed" | "bullets" = "summary") => {
    const userMsg: ChatMessage = {
      id: generateId(),
      role: "user",
      content,
      timestamp: new Date(),
    };

    setSessions((prev) =>
      prev.map((s) =>
        s.id === activeSessionId
          ? { ...s, title: s.messages.length === 0 ? content.slice(0, 40) : s.title, messages: [...s.messages, userMsg] }
          : s
      )
    );

    setIsLoading(true);

    // Simulate agent processing
    await new Promise((r) => setTimeout(r, 1800));

    const response = simulateResponse(content);
    const assistantMsg: ChatMessage = {
      id: generateId(),
      role: "assistant",
      content: response.content || "",
      sources: response.sources,
      confidenceScore: response.confidenceScore,
      coverageInfo: response.coverageInfo,
      contradictions: response.contradictions,
      agentSteps: response.agentSteps,
      answerMode: mode,
      timestamp: new Date(),
      feedback: null,
    };

    setSessions((prev) =>
      prev.map((s) =>
        s.id === activeSessionId ? { ...s, messages: [...s.messages, assistantMsg] } : s
      )
    );
    setIsLoading(false);
  }, [activeSessionId]);

  const setFeedback = useCallback((messageId: string, feedback: "up" | "down") => {
    setSessions((prev) =>
      prev.map((s) =>
        s.id === activeSessionId
          ? { ...s, messages: s.messages.map((m) => (m.id === messageId ? { ...m, feedback } : m)) }
          : s
      )
    );
  }, [activeSessionId]);

  const createSession = useCallback(() => {
    const newSession: ChatSession = {
      id: generateId(),
      title: "New Chat",
      messages: [],
      createdAt: new Date(),
    };
    setSessions((prev) => [newSession, ...prev]);
    setActiveSessionId(newSession.id);
  }, []);

  return {
    sessions,
    activeSession,
    activeSessionId,
    setActiveSessionId,
    sendMessage,
    setFeedback,
    createSession,
    isLoading,
  };
}
