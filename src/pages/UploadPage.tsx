import { useState, useCallback } from "react";
import { useDropzone } from "react-dropzone";
import { motion } from "framer-motion";
import { Upload, FileText, Globe, Image, CheckCircle, Loader2, ArrowLeft, Trash2 } from "lucide-react";
import { useNavigate } from "react-router-dom";
import { UploadedDocument } from "@/types/knowledge";

const generateId = () => Math.random().toString(36).substring(2, 10);

const typeIcons: Record<string, typeof FileText> = {
  pdf: FileText,
  docx: FileText,
  txt: FileText,
  html: Globe,
  png: Image,
  jpg: Image,
  jpeg: Image,
};

const UploadPage = () => {
  const navigate = useNavigate();
  const [documents, setDocuments] = useState<UploadedDocument[]>([
    { id: "d1", filename: "company-policy.pdf", type: "pdf", size: 2400000, pages: 45, chunks: 128, status: "ready", uploadedAt: new Date(Date.now() - 86400000) },
    { id: "d2", filename: "vendor-agreement.docx", type: "docx", size: 890000, pages: 12, chunks: 34, status: "ready", uploadedAt: new Date(Date.now() - 43200000) },
    { id: "d3", filename: "faq-page.html", type: "html", size: 156000, chunks: 18, status: "ready", uploadedAt: new Date(Date.now() - 3600000) },
  ]);

  const onDrop = useCallback((acceptedFiles: File[]) => {
    const newDocs: UploadedDocument[] = acceptedFiles.map((file) => ({
      id: generateId(),
      filename: file.name,
      type: file.name.split(".").pop() || "unknown",
      size: file.size,
      status: "uploading" as const,
      uploadedAt: new Date(),
    }));

    setDocuments((prev) => [...newDocs, ...prev]);

    // Simulate processing
    newDocs.forEach((doc) => {
      setTimeout(() => {
        setDocuments((prev) =>
          prev.map((d) => (d.id === doc.id ? { ...d, status: "processing" as const } : d))
        );
      }, 800);

      setTimeout(() => {
        setDocuments((prev) =>
          prev.map((d) =>
            d.id === doc.id
              ? { ...d, status: "ready" as const, chunks: Math.floor(Math.random() * 80) + 20, pages: Math.floor(Math.random() * 30) + 5 }
              : d
          )
        );
      }, 2500);
    });
  }, []);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      "application/pdf": [".pdf"],
      "text/html": [".html"],
      "text/plain": [".txt"],
      "application/vnd.openxmlformats-officedocument.wordprocessingml.document": [".docx"],
      "image/*": [".png", ".jpg", ".jpeg"],
    },
  });

  const removeDoc = (id: string) => {
    setDocuments((prev) => prev.filter((d) => d.id !== id));
  };

  const formatSize = (bytes: number) => {
    if (bytes > 1000000) return `${(bytes / 1000000).toFixed(1)} MB`;
    return `${(bytes / 1000).toFixed(0)} KB`;
  };

  return (
    <div className="min-h-screen bg-background">
      <div className="max-w-4xl mx-auto py-12 px-6">
        <button onClick={() => navigate("/")} className="flex items-center gap-2 text-sm text-muted-foreground hover:text-foreground mb-8 transition-colors">
          <ArrowLeft className="w-4 h-4" /> Back
        </button>

        <h1 className="font-heading text-3xl font-bold text-foreground mb-2">Document Library</h1>
        <p className="text-muted-foreground mb-8">Upload and manage your knowledge base documents.</p>

        {/* Upload zone */}
        <div
          {...getRootProps()}
          className={`border-2 border-dashed rounded-2xl p-12 text-center cursor-pointer transition-all ${
            isDragActive ? "border-primary bg-primary/5" : "border-border hover:border-muted-foreground/30"
          }`}
        >
          <input {...getInputProps()} />
          <Upload className={`w-10 h-10 mx-auto mb-4 ${isDragActive ? "text-primary" : "text-muted-foreground"}`} />
          <p className="font-heading font-semibold text-foreground mb-1">
            {isDragActive ? "Drop files here" : "Drag & drop documents"}
          </p>
          <p className="text-sm text-muted-foreground">PDF, DOCX, HTML, TXT, PNG, JPG</p>
          <p className="text-xs text-muted-foreground/60 mt-2">Files are chunked (~500 tokens), embedded, and indexed automatically</p>
        </div>

        {/* Pipeline steps */}
        <div className="flex items-center justify-center gap-2 mt-6 text-xs text-muted-foreground">
          {["Load", "Clean", "Chunk", "Embed", "Store"].map((step, i) => (
            <span key={step} className="flex items-center gap-2">
              <span className="px-2 py-1 rounded bg-secondary">{step}</span>
              {i < 4 && <span>→</span>}
            </span>
          ))}
        </div>

        {/* Documents list */}
        <div className="mt-10 space-y-3">
          <h2 className="font-heading font-semibold text-foreground text-lg">{documents.length} Documents</h2>
          {documents.map((doc) => {
            const Icon = typeIcons[doc.type] || FileText;
            return (
              <motion.div
                key={doc.id}
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                className="glass rounded-xl p-4 flex items-center gap-4"
              >
                <Icon className="w-8 h-8 text-primary shrink-0" />
                <div className="flex-1 min-w-0">
                  <p className="font-medium text-sm text-foreground truncate">{doc.filename}</p>
                  <p className="text-xs text-muted-foreground">
                    {formatSize(doc.size)}
                    {doc.pages && ` · ${doc.pages} pages`}
                    {doc.chunks && ` · ${doc.chunks} chunks`}
                  </p>
                </div>
                <div className="flex items-center gap-3">
                  {doc.status === "uploading" && <Loader2 className="w-4 h-4 animate-spin text-muted-foreground" />}
                  {doc.status === "processing" && (
                    <span className="flex items-center gap-1 text-xs text-warning">
                      <Loader2 className="w-3 h-3 animate-spin" /> Processing
                    </span>
                  )}
                  {doc.status === "ready" && <CheckCircle className="w-4 h-4 text-success" />}
                  <button onClick={() => removeDoc(doc.id)} className="text-muted-foreground/40 hover:text-destructive transition-colors">
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              </motion.div>
            );
          })}
        </div>

        <div className="mt-8 text-center">
          <button
            onClick={() => navigate("/chat")}
            className="gradient-primary text-primary-foreground font-heading font-semibold px-8 py-3 rounded-xl glow-primary"
          >
            Start Chatting
          </button>
        </div>
      </div>
    </div>
  );
};

export default UploadPage;
