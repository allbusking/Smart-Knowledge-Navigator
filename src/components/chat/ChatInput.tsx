import { useState } from "react";
import { Send, ListOrdered, FileText, AlignLeft } from "lucide-react";

interface ChatInputProps {
  onSend: (message: string, mode: "summary" | "detailed" | "bullets") => void;
  isLoading: boolean;
}

const ChatInput = ({ onSend, isLoading }: ChatInputProps) => {
  const [input, setInput] = useState("");
  const [mode, setMode] = useState<"summary" | "detailed" | "bullets">("summary");

  const handleSubmit = () => {
    if (!input.trim() || isLoading) return;
    onSend(input.trim(), mode);
    setInput("");
  };

  const modes = [
    { key: "summary" as const, icon: AlignLeft, label: "Summary" },
    { key: "detailed" as const, icon: FileText, label: "Detailed" },
    { key: "bullets" as const, icon: ListOrdered, label: "Bullets" },
  ];

  return (
    <div className="border-t border-border p-4">
      <div className="flex items-center gap-2 mb-3">
        <span className="text-xs text-muted-foreground">Mode:</span>
        {modes.map((m) => (
          <button
            key={m.key}
            onClick={() => setMode(m.key)}
            className={`flex items-center gap-1 px-2 py-1 rounded text-xs transition-colors ${
              mode === m.key ? "bg-primary/10 text-primary" : "text-muted-foreground hover:text-foreground"
            }`}
          >
            <m.icon className="w-3 h-3" />
            {m.label}
          </button>
        ))}
      </div>
      <div className="flex items-end gap-2">
        <textarea
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter" && !e.shiftKey) {
              e.preventDefault();
              handleSubmit();
            }
          }}
          placeholder="Ask anything about your documents..."
          className="flex-1 bg-secondary border border-border rounded-xl px-4 py-3 text-sm text-foreground placeholder:text-muted-foreground resize-none focus:outline-none focus:ring-1 focus:ring-primary min-h-[48px] max-h-32"
          rows={1}
        />
        <button
          onClick={handleSubmit}
          disabled={!input.trim() || isLoading}
          className="gradient-primary text-primary-foreground p-3 rounded-xl disabled:opacity-40 transition-opacity"
        >
          <Send className="w-4 h-4" />
        </button>
      </div>
      <div className="flex gap-2 mt-2">
        {["Simplify this", "Explain more", "Give examples"].map((q) => (
          <button
            key={q}
            onClick={() => setInput(q)}
            className="text-xs px-2 py-1 rounded bg-secondary text-muted-foreground hover:text-foreground transition-colors"
          >
            {q}
          </button>
        ))}
      </div>
    </div>
  );
};

export default ChatInput;
