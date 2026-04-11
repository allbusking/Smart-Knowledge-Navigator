import { useEffect, useRef, useState, type ChangeEvent, type ClipboardEvent, type DragEvent } from "react";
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
  const [isDragOver, setIsDragOver] = useState(false);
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

  const addAttachments = (nextFiles: File[]) => {
    if (nextFiles.length === 0) return;

    const optimisticAttachments = nextFiles.map((file) => ({
      id: generateId(),
      file,
      status: "uploading" as const,
    }));

    setAttachments((prev) => [...prev, ...optimisticAttachments]);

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

  const handleFilesSelected = (event: ChangeEvent<HTMLInputElement>) => {
    const selected = event.target.files;
    if (!selected) return;

    addAttachments(Array.from(selected));
    event.target.value = "";
  };

  const handlePaste = (event: ClipboardEvent<HTMLTextAreaElement>) => {
    const items = Array.from(event.clipboardData.items);
    const imageFiles = items
      .filter((item) => item.kind === "file" && item.type.startsWith("image/"))
      .map((item) => item.getAsFile())
      .filter((file): file is File => file !== null);

    if (imageFiles.length > 0) {
      addAttachments(imageFiles);
    }
  };

  const handleDragOver = (event: DragEvent<HTMLDivElement>) => {
    const hasFiles = Array.from(event.dataTransfer.items).some((item) => item.kind === "file");
    if (!hasFiles) return;
    event.preventDefault();
    setIsDragOver(true);
  };

  const handleDragLeave = (event: DragEvent<HTMLDivElement>) => {
    if (!event.currentTarget.contains(event.relatedTarget as Node | null)) {
      setIsDragOver(false);
    }
  };

  const handleDrop = (event: DragEvent<HTMLDivElement>) => {
    const droppedFiles = Array.from(event.dataTransfer.files);
    if (droppedFiles.length === 0) return;
    event.preventDefault();
    setIsDragOver(false);
    addAttachments(droppedFiles);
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

      <div
        className={`mx-auto w-full max-w-3xl rounded-[28px] border bg-card px-3 py-3 shadow-sm transition-colors ${
          isDragOver ? "border-primary bg-primary/5" : "border-border"
        }`}
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
      >
        {attachments.length > 0 && (
          <div className="mb-3 flex flex-wrap gap-3">
            {attachments.map((attachment, index) => (
              <div
                key={attachment.id}
                className="relative flex min-w-[240px] max-w-full items-center gap-2.5 rounded-[20px] border border-border/80 bg-background px-3 py-2.5 shadow-sm"
              >
                {attachment.file.type.startsWith("image/") ? (
                  <img
                    src={imagePreviews[attachment.id]}
                    alt={attachment.file.name}
                    className="h-12 w-12 rounded-xl object-cover"
                  />
                ) : (
                  <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-secondary text-muted-foreground">
                    <FileText className="h-5 w-5" />
                  </div>
                )}

                <div className="min-w-0 pr-7">
                  <p className="truncate text-sm font-semibold text-foreground">{attachment.file.name}</p>
                  <p className="text-xs text-muted-foreground">
                    {attachment.file.type.startsWith("image/")
                      ? "Photo"
                      : attachment.file.name.split(".").pop()?.toUpperCase() || "Document"}
                    {attachment.status === "uploading" && " · Uploading"}
                    {attachment.status === "ready" && " · Indexed"}
                    {attachment.status === "error" && " · Upload failed"}
                  </p>
                </div>

                {attachment.status === "uploading" && (
                  <Loader2 className="h-4 w-4 animate-spin text-muted-foreground" />
                )}

                <button
                  type="button"
                  onClick={() => removeFile(index)}
                  className="absolute right-2.5 top-2.5 flex h-6 w-6 items-center justify-center rounded-full bg-background text-foreground shadow-sm transition-colors hover:bg-secondary"
                  aria-label={`Remove ${attachment.file.name}`}
                >
                  <X className="h-3.5 w-3.5" />
                </button>
              </div>
            ))}
          </div>
        )}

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
            onPaste={handlePaste}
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
