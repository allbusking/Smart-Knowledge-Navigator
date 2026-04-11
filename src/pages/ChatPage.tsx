import { useState, useRef, useEffect } from "react";
import { useChat } from "@/hooks/useChat";
import ChatSidebar from "@/components/chat/ChatSidebar";
import ChatInput from "@/components/chat/ChatInput";
import MessageBubble from "@/components/chat/MessageBubble";
import SourcePanel from "@/components/chat/SourcePanel";
import { Source } from "@/types/knowledge";
import { Sparkles, Loader2 } from "lucide-react";

const ChatPage = () => {
  const { sessions, activeSession, activeSessionId, setActiveSessionId, sendMessage, setFeedback, createSession, deleteSession, isLoading } = useChat();
  const [showSources, setShowSources] = useState(false);
  const [activeSources, setActiveSources] = useState<Source[]>([]);
  const messagesEnd = useRef<HTMLDivElement>(null);

  useEffect(() => {
    messagesEnd.current?.scrollIntoView({ behavior: "smooth" });
  }, [activeSession.messages]);

  const handleSelectSource = (sources: Source[]) => {
    setActiveSources(sources);
    setShowSources(true);
  };

  return (
    <div className="h-screen flex bg-background">
      <ChatSidebar
        sessions={sessions}
        activeSessionId={activeSessionId}
        onSelectSession={setActiveSessionId}
        onNewSession={createSession}
        onDeleteSession={deleteSession}
      />

      <div className="flex min-w-0 flex-1 flex-col">
        <div className="flex items-center gap-3 border-b border-border px-6 py-4">
          <h2 className="font-heading font-semibold text-sm text-foreground">{activeSession.title}</h2>
          <span className="ml-auto text-xs text-muted-foreground">{activeSession.messages.length} messages</span>
        </div>

        <div className="flex-1 overflow-y-auto">
          {activeSession.messages.length === 0 ? (
            <div className="flex flex-col items-center justify-center h-full text-center px-6">
              <div className="w-16 h-16 rounded-2xl gradient-primary flex items-center justify-center mb-6 glow-primary">
                <Sparkles className="w-8 h-8 text-primary-foreground" />
              </div>
              <h2 className="font-heading text-2xl font-bold text-foreground mb-2">Knowledge OS</h2>
              <p className="text-muted-foreground max-w-md mb-8">
                Ask questions about your uploaded documents. I'll search, analyze, and provide cited answers.
              </p>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-3 max-w-lg w-full">
                {[
                  "Compare refund policies across all contracts",
                  "Summarize the key terms in vendor agreements",
                  "What are the data retention requirements?",
                  "Find contradictions between policy documents",
                ].map((q) => (
                  <button
                    key={q}
                    onClick={() => sendMessage(q)}
                    className="text-left text-sm p-3 rounded-xl bg-secondary hover:bg-secondary/80 text-muted-foreground hover:text-foreground transition-colors"
                  >
                    {q}
                  </button>
                ))}
              </div>
            </div>
          ) : (
            <div className="max-w-3xl mx-auto py-6 px-4 space-y-6">
              {activeSession.messages.map((msg) => (
                <MessageBubble
                  key={msg.id}
                  message={msg}
                  onFeedback={setFeedback}
                  onSelectSource={() => msg.sources && handleSelectSource(msg.sources)}
                />
              ))}
              {isLoading && (
                <div className="flex gap-3">
                  <div className="w-8 h-8 rounded-lg gradient-primary flex items-center justify-center text-xs font-mono text-primary-foreground shrink-0">K</div>
                  <div className="bg-secondary rounded-xl px-4 py-3 flex items-center gap-2">
                    <Loader2 className="w-4 h-4 animate-spin text-primary" />
                    <span className="text-sm text-muted-foreground">Agents processing...</span>
                  </div>
                </div>
              )}
              <div ref={messagesEnd} />
            </div>
          )}
        </div>

        <ChatInput onSend={sendMessage} isLoading={isLoading} />
      </div>

      {showSources && (
        <SourcePanel sources={activeSources} onClose={() => setShowSources(false)} />
      )}
    </div>
  );
};

export default ChatPage;
