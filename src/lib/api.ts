import type { ChatMessage, Source, UploadedDocument } from "@/types/knowledge";

const defaultApiBase = "";

export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || defaultApiBase;

type ApiErrorShape = {
  message?: string;
};

const safeJson = async <T>(response: Response): Promise<T> => {
  if (!response.ok) {
    const text = await response.text();
    let message = text || response.statusText;
    try {
      const parsed = JSON.parse(text) as ApiErrorShape;
      message = parsed.message || message;
    } catch {
      // fall through to text response
    }
    throw new Error(message);
  }
  return response.json() as Promise<T>;
};

export const isApiReachable = async (): Promise<boolean> => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/health`);
    return response.ok;
  } catch {
    return false;
  }
};

export const getDocuments = async (): Promise<UploadedDocument[]> => {
  const response = await fetch(`${API_BASE_URL}/api/documents`);
  const data = await safeJson<{ documents: UploadedDocument[] }>(response);
  return data.documents;
};

export const uploadDocuments = async (files: File[]): Promise<UploadedDocument[]> => {
  const formData = new FormData();
  files.forEach((file) => formData.append("files", file, file.name));

  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), 120000); // 2 minute timeout

  try {
    const response = await fetch(`${API_BASE_URL}/api/documents/upload`, {
      method: "POST",
      body: formData,
      signal: controller.signal,
    });

    const data = await safeJson<{ documents: UploadedDocument[] }>(response);
    return data.documents;
  } finally {
    clearTimeout(timeoutId);
  }
};

export type KnowledgeAnswer = {
  content: string;
  sources: Source[];
  confidenceScore?: number;
  coverageInfo?: string;
  contradictions?: string[];
  agentSteps?: ChatMessage["agentSteps"];
  answerMode?: ChatMessage["answerMode"];
};

export const askKnowledgeBase = async (
  message: string,
  mode: NonNullable<ChatMessage["answerMode"]> = "summary",
): Promise<KnowledgeAnswer> => {
  const response = await fetch(`${API_BASE_URL}/api/chat`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ message, mode }),
  });

  return safeJson<KnowledgeAnswer>(response);
};
