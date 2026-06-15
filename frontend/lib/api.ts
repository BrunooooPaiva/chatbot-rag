export const API_URL =
  process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export type Source = {
  source: string;
  page?: number | null;
  score: number;
  snippet: string;
};

export type DocumentRecord = {
  id: string;
  name: string;
  source_type: "pdf" | "url";
  source: string;
  status: "indexing" | "ready" | "error";
  chunk_count: number;
  ingested_at: string;
  error?: string;
};

export type ChatMessage = {
  role: "user" | "assistant";
  content: string;
  sources?: Source[];
};

export async function fetchDocuments(): Promise<DocumentRecord[]> {
  const response = await fetch(`${API_URL}/documents`, { cache: "no-store" });
  if (!response.ok) {
    throw new Error("Falha ao carregar documentos");
  }
  return response.json();
}

export async function uploadPdf(file: File): Promise<DocumentRecord> {
  const formData = new FormData();
  formData.append("file", file);
  const response = await fetch(`${API_URL}/documents/upload`, {
    method: "POST",
    body: formData,
  });
  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    throw new Error(error.detail ?? "Falha no upload do PDF");
  }
  const data = await response.json();
  return data.document;
}

export async function ingestUrl(url: string): Promise<DocumentRecord> {
  const response = await fetch(`${API_URL}/ingest/url`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ url }),
  });
  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    throw new Error(error.detail ?? "Falha ao indexar URL");
  }
  const data = await response.json();
  return data.document;
}

export async function deleteDocument(id: string): Promise<void> {
  const response = await fetch(`${API_URL}/documents/${id}`, {
    method: "DELETE",
  });
  if (!response.ok) {
    throw new Error("Falha ao remover documento");
  }
}

export async function streamChat(
  message: string,
  history: ChatMessage[],
  onToken: (token: string) => void,
  onSources: (sources: Source[]) => void,
): Promise<void> {
  const response = await fetch(`${API_URL}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      message,
      history: history.map(({ role, content }) => ({ role, content })),
      stream: true,
    }),
  });

  if (!response.ok || !response.body) {
    throw new Error("Falha ao enviar mensagem");
  }

  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;

    buffer += decoder.decode(value, { stream: true });
    const parts = buffer.split("\n\n");
    buffer = parts.pop() ?? "";

    for (const part of parts) {
      const line = part.trim();
      if (!line.startsWith("data:")) continue;
      const payload = JSON.parse(line.replace(/^data:\s*/, ""));
      if (payload.type === "token") {
        onToken(payload.content);
      } else if (payload.type === "sources") {
        onSources(payload.sources ?? []);
      }
    }
  }
}
