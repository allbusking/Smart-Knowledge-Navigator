import { FileText, MessageSquare, SquarePen, Trash2 } from "lucide-react";
import { ChatSession } from "@/types/knowledge";
import { useNavigate } from "react-router-dom";

interface ChatSidebarProps {
  sessions: ChatSession[];
  activeSessionId: string;
  onSelectSession: (id: string) => void;
  onNewSession: () => void;
  onDeleteSession: (id: string) => void;
}

const ChatSidebar = ({
  sessions,
  activeSessionId,
  onSelectSession,
  onNewSession,
  onDeleteSession,
}: ChatSidebarProps) => {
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
        <div className="">
          <button
            onClick={onNewSession}
            className="w-full flex items-center gap-1 rounded-xl  py-2 text-left text-base font-medium text-foreground transition-colors hover:bg-secondary/60"
          >
            <span className="flex h-8 w-8 items-center justify-center rounded-xl">
              <SquarePen className="h-4 w-4" />
            </span>
            <span>New chat</span>
          </button>

          <button
            onClick={() => navigate("/upload")}
            className="w-full flex items-center gap-1 rounded-xl  py-2 text-left text-base font-medium text-muted-foreground transition-colors hover:bg-secondary/60 hover:text-foreground"
          >
            <span className="flex h-8 w-8 items-center justify-center rounded-xl">
              <FileText className="h-4 w-4" />
            </span>
            <span>Manage documents</span>
          </button>
        </div>
      </div>

      <div className="flex-1 overflow-y-auto p-2 space-y-1">
        {sessions.map((session) => (
          <div
            key={session.id}
            className={`group flex items-center gap-2 rounded-lg px-3 py-2 text-sm transition-colors ${
              session.id === activeSessionId
                ? "bg-primary/10 text-primary"
                : "text-muted-foreground hover:bg-secondary/50"
            }`}
          >
            <button
              onClick={() => onSelectSession(session.id)}
              className="flex min-w-0 flex-1 items-center gap-2 text-left"
            >
              <MessageSquare className="w-4 h-4 shrink-0" />
              <span className="truncate">{session.title}</span>
            </button>
            <button
              type="button"
              onClick={(event) => {
                event.stopPropagation();
                onDeleteSession(session.id);
              }}
              className="shrink-0 rounded-md p-1 text-muted-foreground opacity-0 transition hover:bg-destructive/10 hover:text-destructive group-hover:opacity-100 focus:opacity-100"
              aria-label={`Delete ${session.title}`}
              title="Delete chat"
            >
              <Trash2 className="h-4 w-4" />
            </button>
          </div>
        ))}
      </div>
    </div>
  );
};

export default ChatSidebar;
