export const API = process.env.NEXT_PUBLIC_API_BASE ?? "http://localhost:8000/api";

export type Workspace = { id: number; name: string };
export type Stats = { documents: number; chunks: number; memories: number; messages: number };
export type DocumentItem = { id: number; title: string; source_type: string; created_at: string };
export type Memory = { id: number; kind: string; content: string };
export type SearchHit = { document_id: number; title: string; heading: string; excerpt: string; score: number; matched_by?: string };
export type Citation = SearchHit & { number: number; chunk_id: number; cited: boolean };
export type ChatResult = { answer: string; mode: "claude" | "openai" | "extractive"; citations: Citation[]; retrieval_count: number };
export type IngestResult = { document_id: number; chunks_created: number; memories_extracted: number };

export class ApiError extends Error {}

async function call<T>(path: string, init?: RequestInit): Promise<T> {
  let response: Response;
  try {
    response = await fetch(`${API}${path}`, init);
  } catch {
    throw new ApiError("Cannot reach the Orbit API. Start the backend on port 8000.");
  }
  if (!response.ok) {
    const body = await response.json().catch(() => null);
    throw new ApiError(typeof body?.detail === "string" ? body.detail : `Request failed (${response.status})`);
  }
  return response.status === 204 ? (undefined as T) : response.json();
}

const json = (body: unknown): RequestInit => ({
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify(body),
});

export const api = {
  config: () => call<{ demo: boolean }>("/config"),
  workspaces: () => call<Workspace[]>("/workspaces"),
  createWorkspace: (name: string) => call<Workspace>("/workspaces", json({ name })),
  stats: (id: number) => call<Stats>(`/workspaces/${id}/stats`),
  documents: (id: number) => call<DocumentItem[]>(`/workspaces/${id}/documents`),
  memories: (id: number) => call<Memory[]>(`/workspaces/${id}/memories`),
  ingest: (id: number, title: string, content: string) =>
    call<IngestResult>(`/workspaces/${id}/documents`, json({ title, content })),
  upload: (id: number, file: File) => {
    const form = new FormData();
    form.append("file", file);
    return call<IngestResult>(`/workspaces/${id}/upload`, { method: "POST", body: form });
  },
  seed: (id: number) => call<IngestResult[]>(`/workspaces/${id}/seed`, { method: "POST" }),
  remove: (id: number, documentId: number) => call<void>(`/workspaces/${id}/documents/${documentId}`, { method: "DELETE" }),
  search: (id: number, q: string) => call<SearchHit[]>(`/workspaces/${id}/search?q=${encodeURIComponent(q)}`),
  chat: (id: number, question: string) => call<ChatResult>(`/workspaces/${id}/chat`, json({ question })),
};
