import { useEffect, useRef, useState, type ChangeEvent } from "react";
import { ArrowUp, FileText, Loader2, Plus, X } from "lucide-react";
import {
  DropdownMenu,
  DropdownMenuTrigger,
  DropdownMenuContent,
  DropdownMenuItem,
} from "@/components/ui/dropdown-menu";
import { uploadDocuments } from "@/lib/api";
import { toast } from "sonner";

interface ChatInputProps {
  onSend: (message: string) => void;
  isLoading: boolean;
}

interface AttachmentItem {
  id: string;
  file: File;
  status: "uploading" | "ready" | "error";
}

const generateId = () => Math.random().toString(36).substring(2, 10);

const formatFileSize = (size: number) => {
  if (size < 1024) return `${size} B`;
  const kb = size / 1024;
  if (kb < 1024) return `${kb.toFixed(1)} KB`;
  return `${(kb / 1024).toFixed(1)} MB`;
};

const ChatInput = ({ onSend, isLoading }: ChatInputProps) => {
  const [input, setInput] = useState("");
  const [attachments, setAttachments] = useState<AttachmentItem[]>([]);
  const [imagePreviews, setImagePreviews] = useState<Record<string, string>>({});
  const fileInputRef = useRef<HTMLInputElement | null>(null);
  const photoInputRef = useRef<HTMLInputElement | null>(null);
  const textareaRef = useRef<HTMLTextAreaElement | null>(null);

  useEffect(() => {
    if (!textareaRef.current) return;
    textareaRef.current.style.height = "0px";
    textareaRef.current.style.height = `${Math.min(textareaRef.current.scrollHeight, 200)}px`;
  }, [input]);

  useEffect(() => {
    const nextPreviews: Record<string, string> = {};

    attachments.forEach((attachment) => {
      if (attachment.file.type.startsWith("image/")) {
        nextPreviews[attachment.id] = URL.createObjectURL(attachment.file);
      }
    });

    setImagePreviews(nextPreviews);

    return () => {
      Object.values(nextPreviews).forEach((url) => URL.revokeObjectURL(url));
    };
  }, [attachments]);

  const handleSubmit = () => {
    if (!input.trim() || isLoading) return;
    onSend(input.trim());
    setInput("");
    setAttachments([]);
  };

  const handleFilesSelected = (event: ChangeEvent<HTMLInputElement>) => {
    const selected = event.target.files;
    if (!selected) return;

    const nextFiles = Array.from(selected);
    const optimisticAttachments = nextFiles.map((file) => ({
      id: generateId(),
      file,
      status: "uploading" as const,
    }));

    setAttachments((prev) => [...prev, ...optimisticAttachments]);
    event.target.value = "";

    const upload = async () => {
      try {
        const uploadedDocs = await uploadDocuments(nextFiles);
        setAttachments((prev) =>
          prev.map((attachment) =>
            optimisticAttachments.some(
              (optimistic) =>
                optimistic.id === attachment.id &&
                uploadedDocs.some(
                  (doc) => doc.filename === optimistic.file.name && doc.size === optimistic.file.size,
                ),
            )
              ? { ...attachment, status: "ready" }
              : attachment,
          ),
        );
        toast.success(`Indexed ${uploadedDocs.length} document${uploadedDocs.length === 1 ? "" : "s"}.`);
      } catch (error) {
        setAttachments((prev) =>
          prev.map((attachment) =>
            optimisticAttachments.some((optimistic) => optimistic.id === attachment.id)
              ? { ...attachment, status: "error" }
              : attachment,
          ),
        );
        toast.error(error instanceof Error ? error.message : "Upload failed.");
      }
    };

    void upload();
  };

  const removeFile = (index: number) => {
    setAttachments((prev) => prev.filter((_, i) => i !== index));
  };

  const openFilePicker = () => fileInputRef.current?.click();
  const openPhotoPicker = () => photoInputRef.current?.click();

  return (
    <div className="border-t border-border bg-background px-4 py-4">
      <input
        ref={fileInputRef}
        type="file"
        multiple
        accept=".pdf,.doc,.docx,.txt,.csv,.xlsx,.ppt,.pptx"
        className="hidden"
        onChange={handleFilesSelected}
      />
      <input
        ref={photoInputRef}
        type="file"
        multiple
        accept="image/*"
        className="hidden"
        onChange={handleFilesSelected}
      />

      {attachments.length > 0 && (
        <div className="mx-auto mb-3 flex w-full max-w-3xl flex-wrap gap-2">
          {attachments.map((attachment, index) => (
            <div
              key={attachment.id}
              className="flex max-w-full items-center gap-3 rounded-2xl border border-border bg-card px-3 py-2 shadow-sm"
            >
              {attachment.file.type.startsWith("image/") ? (
                <img
                  src={imagePreviews[attachment.id]}
                  alt={attachment.file.name}
                  className="h-10 w-10 rounded-lg object-cover"
                />
              ) : (
                <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-secondary text-muted-foreground">
                  <FileText className="h-4 w-4" />
                </div>
              )}
              <div className="min-w-0">
                <p className="max-w-[12rem] truncate text-sm text-foreground">{attachment.file.name}</p>
                <p className="text-xs text-muted-foreground">
                  {formatFileSize(attachment.file.size)}
                  {attachment.status === "uploading" && " · Uploading"}
                  {attachment.status === "ready" && " · Indexed"}
                  {attachment.status === "error" && " · Upload failed"}
                </p>
              </div>
              {attachment.status === "uploading" && <Loader2 className="h-4 w-4 animate-spin text-muted-foreground" />}
              <button
                type="button"
                onClick={() => removeFile(index)}
                className="rounded-full p-1 text-muted-foreground transition-colors hover:bg-secondary hover:text-foreground"
                aria-label={`Remove ${attachment.file.name}`}
              >
                <X className="w-3 h-3" />
              </button>
            </div>
          ))}
        </div>
      )}

      <div className="mx-auto w-full max-w-3xl rounded-[28px] border border-border bg-card px-3 py-3 shadow-sm">
        <div className="flex items-end gap-3">
          <DropdownMenu>
            <DropdownMenuTrigger asChild>
              <button
                type="button"
                className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full border border-border bg-secondary text-muted-foreground transition-colors hover:text-foreground"
                aria-label="Attach files"
              >
                <Plus className="h-4 w-4" />
              </button>
            </DropdownMenuTrigger>
            <DropdownMenuContent align="start" sideOffset={8}>
              <DropdownMenuItem onClick={openFilePicker}>Document & files</DropdownMenuItem>
              <DropdownMenuItem onClick={openPhotoPicker}>Photos</DropdownMenuItem>
            </DropdownMenuContent>
          </DropdownMenu>

          <textarea
            ref={textareaRef}
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Enter" && !e.shiftKey) {
                e.preventDefault();
                handleSubmit();
              }
            }}
            placeholder="Ask anything about your document..."
            className="min-h-[24px] max-h-[200px] flex-1 resize-none bg-transparent px-1 py-2 text-sm text-foreground placeholder:text-muted-foreground focus:outline-none"
            rows={1}
          />

          <button
            onClick={handleSubmit}
            disabled={!input.trim() || isLoading}
            className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-foreground text-background transition-opacity disabled:cursor-not-allowed disabled:opacity-30"
            aria-label="Send message"
          >
            <ArrowUp className="h-4 w-4" />
          </button>
        </div>
      </div>
    </div>
  );
};

export default ChatInput;
