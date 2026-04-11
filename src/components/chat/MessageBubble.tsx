import { motion } from "framer-motion";
import { ThumbsUp, ThumbsDown, ChevronDown, ChevronUp } from "lucide-react";
import { ChatMessage } from "@/types/knowledge";
import { useState } from "react";

interface MessageBubbleProps {
  message: ChatMessage;
  onFeedback?: (id: string, feedback: "up" | "down") => void;
  onSelectSource?: () => void;
}

const MessageBubble = ({ message, onFeedback, onSelectSource }: MessageBubbleProps) => {
  const [showSteps, setShowSteps] = useState(false);
  const isUser = message.role === "user";

  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      className={`flex gap-3 ${isUser ? "justify-end" : ""}`}
    >
      {!isUser && (
        <div className="w-8 h-8 rounded-lg gradient-primary flex items-center justify-center text-xs font-mono text-primary-foreground shrink-0 mt-1">
          K
        </div>
      )}

      <div className={`max-w-2xl ${isUser ? "order-first" : ""}`}>
        <div className={`rounded-xl px-4 py-3 text-sm ${isUser ? "bg-primary/10 text-foreground" : "bg-secondary text-foreground"}`}>
          {/* Content with basic markdown rendering */}
          <div className="whitespace-pre-wrap leading-relaxed">
            {message.content.split("\n").map((line, i) => {
              if (line.startsWith("**") && line.endsWith("**")) {
                return <p key={i} className="font-semibold my-1">{line.replace(/\*\*/g, "")}</p>;
              }
              if (line.startsWith("⚠️")) {
                return <p key={i} className="text-warning my-2 font-medium">{line}</p>;
              }
              if (line.match(/^\d+\./)) {
                return <p key={i} className="ml-2 my-1">{line.replace(/\*\*(.*?)\*\*/g, "$1")}</p>;
              }
              return <p key={i} className="my-0.5">{line.replace(/\*\*(.*?)\*\*/g, "$1")}</p>;
            })}
          </div>
        </div>

        {!isUser && (
          <div className="mt-2 space-y-2">
            {/* Metadata row */}
            <div className="flex items-center gap-3 flex-wrap">
              {message.confidenceScore && (
                <span className={`text-xs px-2 py-0.5 rounded-full ${
                  message.confidenceScore > 0.8 ? "bg-success/10 text-success" : "bg-warning/10 text-warning"
                }`}>
                  {Math.round(message.confidenceScore * 100)}% confidence
                </span>
              )}
              {message.coverageInfo && (
                <span className="text-xs px-2 py-0.5 rounded-full bg-info/10 text-info">
                  {message.coverageInfo}
                </span>
              )}
              {message.sources && message.sources.length > 0 && (
                <button
                  onClick={onSelectSource}
                  className="text-xs px-2 py-0.5 rounded-full bg-primary/10 text-primary hover:bg-primary/20 transition-colors"
                >
                  {message.sources.length} sources
                </button>
              )}
            </div>

            {/* Contradictions */}
            {message.contradictions && message.contradictions.length > 0 && (
              <div className="bg-warning/5 border border-warning/20 rounded-lg p-2">
                <p className="text-xs font-medium text-warning">⚠️ Contradictions detected:</p>
                {message.contradictions.map((c, i) => (
                  <p key={i} className="text-xs text-muted-foreground mt-1">{c}</p>
                ))}
              </div>
            )}

            {/* Agent steps toggle */}
            {message.agentSteps && (
              <button
                onClick={() => setShowSteps(!showSteps)}
                className="flex items-center gap-1 text-xs text-muted-foreground hover:text-foreground transition-colors"
              >
                {showSteps ? <ChevronUp className="w-3 h-3" /> : <ChevronDown className="w-3 h-3" />}
                {showSteps ? "Hide" : "Show"} agent pipeline
              </button>
            )}

            {showSteps && message.agentSteps && (
              <div className="bg-card rounded-lg p-3 space-y-1.5 border border-border">
                {message.agentSteps.map((step, i) => (
                  <div key={i} className="flex items-center gap-2 text-xs">
                    <span className="text-primary">✓</span>
                    <span className="font-medium text-foreground w-32">{step.agent}</span>
                    <span className="text-muted-foreground flex-1">{step.detail}</span>
                    {step.duration && (
                      <span className="text-muted-foreground/60 font-mono">{step.duration}ms</span>
                    )}
                  </div>
                ))}
              </div>
            )}

            {/* Feedback */}
            <div className="flex items-center gap-1">
              <button
                onClick={() => onFeedback?.(message.id, "up")}
                className={`p-1.5 rounded transition-colors ${
                  message.feedback === "up" ? "text-primary bg-primary/10" : "text-muted-foreground/40 hover:text-foreground"
                }`}
              >
                <ThumbsUp className="w-3.5 h-3.5" />
              </button>
              <button
                onClick={() => onFeedback?.(message.id, "down")}
                className={`p-1.5 rounded transition-colors ${
                  message.feedback === "down" ? "text-destructive bg-destructive/10" : "text-muted-foreground/40 hover:text-foreground"
                }`}
              >
                <ThumbsDown className="w-3.5 h-3.5" />
              </button>
            </div>
          </div>
        )}
      </div>

      {isUser && (
        <div className="w-8 h-8 rounded-lg bg-secondary flex items-center justify-center text-xs font-mono text-muted-foreground shrink-0 mt-1">
          U
        </div>
      )}
    </motion.div>
  );
};

export default MessageBubble;
