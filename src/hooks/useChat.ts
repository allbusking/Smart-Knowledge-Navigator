import { useState, useCallback } from "react";
import { ChatMessage, ChatSession } from "@/types/knowledge";
import { askKnowledgeBase } from "@/lib/api";
import { demoAnswer, demoAgentSteps, demoSources } from "@/lib/mockKnowledge";

const generateId = () => Math.random().toString(36).substring(2, 10);

const simulateResponse = (query: string): Partial<ChatMessage> => ({
  ...demoAnswer(query),
  sources: demoSources,
  agentSteps: demoAgentSteps,
});

export function useChat() {
  const [sessions, setSessions] = useState<ChatSession[]>([
    { id: "default", title: "New Chat", messages: [], createdAt: new Date() },
  ]);
  const [activeSessionId, setActiveSessionId] = useState("default");
  const [isLoading, setIsLoading] = useState(false);

  const activeSession = sessions.find((s) => s.id === activeSessionId) || sessions[0];

  const sendMessage = useCallback(async (content: string, mode: "summary" | "detailed" | "bullets" = "summary") => {
    const sessionId = activeSessionId;
    const userMsg: ChatMessage = {
      id: generateId(),
      role: "user",
      content,
      timestamp: new Date(),
    };

    setSessions((prev) =>
      prev.map((s) =>
        s.id === sessionId
          ? { ...s, title: s.messages.length === 0 ? content.slice(0, 40) : s.title, messages: [...s.messages, userMsg] }
          : s
      )
    );

    setIsLoading(true);

    let response: Partial<ChatMessage>;
    try {
      response = await askKnowledgeBase(content, mode);
    } catch {
      await new Promise((r) => setTimeout(r, 1200));
      response = simulateResponse(content);
    }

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
        s.id === sessionId ? { ...s, messages: [...s.messages, assistantMsg] } : s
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

  const deleteSession = useCallback(
    (id: string) => {
      setSessions((prev) => {
        const next = prev.filter((session) => session.id !== id);
        if (next.length === 0) {
          const fallback: ChatSession = {
            id: "default",
            title: "New Chat",
            messages: [],
            createdAt: new Date(),
          };
          setActiveSessionId(fallback.id);
          return [fallback];
        }

        if (id === activeSessionId) {
          setActiveSessionId(next[0].id);
        }

        return next;
      });
    },
    [activeSessionId],
  );

  return {
    sessions,
    activeSession,
    activeSessionId,
    setActiveSessionId,
    sendMessage,
    setFeedback,
    createSession,
    deleteSession,
    isLoading,
  };
}

