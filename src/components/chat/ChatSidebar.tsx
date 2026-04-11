import { Plus, MessageSquare } from "lucide-react";
import { ChatSession } from "@/types/knowledge";
import { useNavigate } from "react-router-dom";

interface ChatSidebarProps {
  sessions: ChatSession[];
  activeSessionId: string;
  onSelectSession: (id: string) => void;
  onNewSession: () => void;
}

const ChatSidebar = ({ sessions, activeSessionId, onSelectSession, onNewSession }: ChatSidebarProps) => {
  const navigate = useNavigate();

  return (
    <div className="w-64 h-full border-r border-border bg-card/50 flex flex-col">
      <div className="p-4 border-b border-border">
        <button
          onClick={() => navigate("/")}
          className="font-heading font-bold text-lg text-gradient mb-4 block"
        >
          Knowledge OS
        </button>
        <button
          onClick={onNewSession}
          className="w-full flex items-center gap-2 px-3 py-2 rounded-lg bg-secondary hover:bg-secondary/80 text-sm font-medium text-foreground transition-colors"
        >
          <Plus className="w-4 h-4" />
          New Chat
        </button>
      </div>

      <div className="flex-1 overflow-y-auto p-2 space-y-1">
        {sessions.map((session) => (
          <button
            key={session.id}
            onClick={() => onSelectSession(session.id)}
            className={`w-full text-left px-3 py-2 rounded-lg text-sm truncate flex items-center gap-2 transition-colors ${
              session.id === activeSessionId
                ? "bg-primary/10 text-primary"
                : "text-muted-foreground hover:bg-secondary/50"
            }`}
          >
            <MessageSquare className="w-4 h-4 shrink-0" />
            {session.title}
          </button>
        ))}
      </div>

      <div className="p-4 border-t border-border">
        <button
          onClick={() => navigate("/upload")}
          className="w-full text-sm text-muted-foreground hover:text-foreground transition-colors"
        >
          📄 Manage Documents
        </button>
      </div>
    </div>
  );
};

export default ChatSidebar;
