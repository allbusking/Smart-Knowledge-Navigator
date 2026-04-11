import { Source } from "@/types/knowledge";
import { FileText, Globe, Image, X } from "lucide-react";

interface SourcePanelProps {
  sources: Source[];
  onClose: () => void;
}

const typeIcon = {
  pdf: FileText,
  docx: FileText,
  text: FileText,
  html: Globe,
  image: Image,
};

const SourcePanel = ({ sources, onClose }: SourcePanelProps) => {
  return (
    <div className="w-80 border-l border-border bg-card/50 flex flex-col h-full">
      <div className="p-4 border-b border-border flex items-center justify-between">
        <h3 className="font-heading font-semibold text-sm text-foreground">Sources</h3>
        <button onClick={onClose} className="text-muted-foreground hover:text-foreground">
          <X className="w-4 h-4" />
        </button>
      </div>

      <div className="flex-1 overflow-y-auto p-4 space-y-3">
        {sources.map((source) => {
          const Icon = typeIcon[source.type] || FileText;
          return (
            <div key={source.id} className="bg-secondary rounded-xl p-4 space-y-2">
              <div className="flex items-center gap-2">
                <Icon className="w-4 h-4 text-primary" />
                <span className="text-sm font-medium text-foreground truncate">{source.filename}</span>
              </div>
              {source.page && (
                <span className="text-xs text-muted-foreground">Page {source.page}{source.section ? ` · ${source.section}` : ""}</span>
              )}
              <p className="text-xs text-muted-foreground leading-relaxed border-l-2 border-primary/30 pl-2">
                "{source.snippet}"
              </p>
              <div className="flex items-center justify-between">
                <span className={`text-xs px-2 py-0.5 rounded-full ${
                  source.relevanceScore > 0.85 ? "bg-success/10 text-success" : "bg-warning/10 text-warning"
                }`}>
                  {Math.round(source.relevanceScore * 100)}% relevant
                </span>
                <span className="text-xs text-muted-foreground/50 uppercase">{source.type}</span>
              </div>
            </div>
          );
        })}
      </div>

      <div className="p-4 border-t border-border">
        <p className="text-xs text-muted-foreground text-center">
          Sources are ranked by relevance and recency
        </p>
      </div>
    </div>
  );
};

export default SourcePanel;
