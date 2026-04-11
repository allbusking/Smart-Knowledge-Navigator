export interface Source {
  id: string;
  filename: string;
  page?: number;
  section?: string;
  snippet: string;
  relevanceScore: number;
  type: "pdf" | "html" | "txt" | "text" | "docx" | "image";
}

export interface AgentStep {
  agent: string;
  status: "pending" | "running" | "done";
  detail: string;
  duration?: number;
}

export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  sources?: Source[];
  confidenceScore?: number;
  coverageInfo?: string;
  contradictions?: string[];
  agentSteps?: AgentStep[];
  answerMode?: "summary" | "detailed" | "bullets";
  timestamp: Date;
  feedback?: "up" | "down" | null;
}

export interface ChatSession {
  id: string;
  title: string;
  messages: ChatMessage[];
  createdAt: Date;
}

export interface UploadedDocument {
  id: string;
  filename: string;
  type: string;
  size: number;
  pages?: number;
  chunks?: number;
  status: "uploading" | "processing" | "ready" | "error";
  uploadedAt: Date | string;
}
