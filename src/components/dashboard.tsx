"use client";

import { CheckCircle2, Database, FileUp, Loader2, Plus, Search, Upload, X } from "lucide-react";
import { FormEvent, useCallback, useEffect, useRef, useState } from "react";
import { api, ApiError, type DocumentItem, type Memory, type SearchHit, type Stats, type Workspace } from "@/lib/api";
import { ChatPanel } from "./chat-panel";
import { KnowledgePanel } from "./knowledge-panel";
import { field, Modal, Stat } from "./ui";

const EMPTY: Stats = { documents: 0, chunks: 0, memories: 0, messages: 0 };

export function Dashboard() {
  const [workspaces, setWorkspaces] = useState<Workspace[]>([]);
  const [workspace, setWorkspace] = useState<Workspace | null>(null);
  const [stats, setStats] = useState<Stats>(EMPTY);
  const [documents, setDocuments] = useState<DocumentItem[]>([]);
  const [memories, setMemories] = useState<Memory[]>([]);
  const [notice, setNotice] = useState<{ text: string; error?: boolean } | null>(null);
  const [ingestOpen, setIngestOpen] = useState(false);
  const [searchOpen, setSearchOpen] = useState(false);
  const [title, setTitle] = useState("");
  const [content, setContent] = useState("");
  const [query, setQuery] = useState("");
  const [hits, setHits] = useState<SearchHit[]>([]);
  const [busy, setBusy] = useState(false);
  const [demo, setDemo] = useState(false);
  const fileInput = useRef<HTMLInputElement>(null);

  const fail = (error: unknown) => setNotice({ text: error instanceof ApiError ? error.message : "Something went wrong.", error: true });

  const refresh = useCallback(async (id: number) => {
    try {
      const [s, d, m] = await Promise.all([api.stats(id), api.documents(id), api.memories(id)]);
      setStats(s);
      setDocuments(d);
      setMemories(m);
    } catch (error) {
      fail(error);
    }
  }, []);

  useEffect(() => {
    api.config().then((c) => setDemo(c.demo)).catch(() => undefined);
    api.workspaces().then((items) => { setWorkspaces(items); setWorkspace(items[0] ?? null); }).catch(fail);
  }, []);
  useEffect(() => { if (workspace) void refresh(workspace.id); }, [workspace, refresh]);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => { if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") { e.preventDefault(); setSearchOpen(true); } };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  useEffect(() => {
    if (!workspace || query.trim().length < 2) { setHits([]); return; }
    const timer = setTimeout(() => api.search(workspace.id, query).then(setHits).catch(() => setHits([])), 200);
    return () => clearTimeout(timer);
  }, [query, workspace]);

  const indexed = (count: number, memoriesFound: number) =>
    setNotice({ text: `Indexed ${count} chunk${count === 1 ? "" : "s"} and extracted ${memoriesFound} memor${memoriesFound === 1 ? "y" : "ies"}.` });

  async function run(task: () => Promise<void>) {
    if (!workspace) return;
    setBusy(true);
    try { await task(); await refresh(workspace.id); } catch (error) { fail(error); } finally { setBusy(false); }
  }

  const ingest = (event: FormEvent) => {
    event.preventDefault();
    if (!workspace || !title.trim() || !content.trim()) return;
    void run(async () => {
      const r = await api.ingest(workspace.id, title.trim(), content);
      indexed(r.chunks_created, r.memories_extracted);
      setTitle(""); setContent(""); setIngestOpen(false);
    });
  };
  const upload = (file: File | undefined) => {
    if (!workspace || !file) return;
    void run(async () => { const r = await api.upload(workspace.id, file); indexed(r.chunks_created, r.memories_extracted); });
  };
  const loadSamples = () => {
    if (!workspace) return;
    void run(async () => {
      const r = await api.seed(workspace.id);
      setNotice({ text: r.length ? `Loaded ${r.length} sample documents.` : "Sample documents are already loaded." });
    });
  };
  const createWorkspace = () => {
    const name = prompt("Workspace name")?.trim();
    if (!name) return;
    api.createWorkspace(name).then((w) => { setWorkspaces((x) => [...x, w]); setWorkspace(w); }).catch(fail);
  };

  const btn = "flex items-center gap-2 rounded-full border border-rule bg-paper-card px-3.5 py-2 text-[13px] text-ink-soft hover:border-ink hover:text-ink disabled:opacity-50";
  return (
    <main className="min-h-screen bg-paper text-ink">
      <div className="mx-auto flex min-h-screen max-w-[1400px]">
        <aside className="hidden w-56 shrink-0 flex-col border-r border-rule bg-paper-deep/60 px-5 py-7 md:flex">
          <div className="mb-10 flex items-baseline gap-1.5">
            <span className="display text-2xl italic">Orbit</span>
            <span className="mono text-[9px] uppercase tracking-widest text-ink-faint">notes</span>
          </div>
          <button onClick={() => setSearchOpen(true)} className="mb-8 flex items-center gap-2 border-b border-rule pb-2 text-sm text-ink-faint hover:text-ink">
            <Search className="h-3.5 w-3.5" /><span className="flex-1 text-left">Search</span><kbd className="mono text-[9px]">⌘K</kbd>
          </button>
          <p className="mono pb-2 text-[10px] uppercase tracking-[.16em] text-ink-faint">Notebooks</p>
          {workspaces.map((item) => (
            <button key={item.id} onClick={() => setWorkspace(item)} className={`mb-0.5 w-full rounded px-2 py-1.5 text-left text-sm ${workspace?.id === item.id ? "bg-paper-card font-medium shadow-[inset_2px_0_0_#b4492b]" : "text-ink-soft hover:bg-paper-card/60"}`}>{item.name}</button>
          ))}
          {!demo && <button onClick={createWorkspace} className="mt-1 flex items-center gap-1.5 px-2 py-1.5 text-sm text-ink-faint hover:text-clay"><Plus className="h-3.5 w-3.5" />New notebook</button>}
          <p className="mt-auto text-xs leading-relaxed text-ink-faint">
            Retrieval is BM25 keyword ranking. Every answer shows the passages it came from.
          </p>
        </aside>

        <section className="min-w-0 flex-1">
          <header className="flex flex-wrap items-center justify-between gap-3 px-6 py-5 md:px-10">
            <p className="mono text-[11px] uppercase tracking-[.16em] text-ink-faint">{workspace?.name ?? "Loading"}</p>
            <div className="flex flex-wrap items-center gap-2">
              {!demo && <button onClick={loadSamples} disabled={busy || !workspace} className={btn}><Database className="h-3.5 w-3.5" />Load samples</button>}
              {!demo && <button onClick={() => fileInput.current?.click()} disabled={busy || !workspace} className={btn}><FileUp className="h-3.5 w-3.5" />Upload</button>}
              <input ref={fileInput} type="file" accept=".md,.markdown,.txt,.rst" hidden onChange={(e) => { upload(e.target.files?.[0]); e.target.value = ""; }} aria-label="Upload file" />
              {!demo && <button onClick={() => setIngestOpen(true)} disabled={!workspace} className="flex items-center gap-2 rounded-full bg-clay px-4 py-2 text-[13px] font-medium text-paper-card hover:bg-ink disabled:opacity-50"><Plus className="h-3.5 w-3.5" />New note</button>}
            </div>
          </header>

          <div className="px-6 pb-16 md:px-10">
            {demo && (
              <p role="note" className="mb-6 rounded border border-rule bg-paper-card px-3 py-2 text-sm text-ink-soft">
                <b className="font-medium text-ink">Read-only demo</b> with sample engineering notes. Answers are extractive (no LLM key on this server). Clone the repo to add your own notes.
              </p>
            )}
            {notice && (
              <div role={notice.error ? "alert" : "status"} className={`mb-6 flex items-center gap-2 rounded border px-3 py-2 text-sm ${notice.error ? "border-clay/40 bg-clay-soft text-clay" : "border-moss/30 bg-moss-soft text-moss"}`}>
                {busy ? <Loader2 className="h-3.5 w-3.5 animate-spin" /> : <CheckCircle2 className="h-3.5 w-3.5" />}{notice.text}
                <button onClick={() => setNotice(null)} className="ml-auto" aria-label="Dismiss"><X className="h-3.5 w-3.5" /></button>
              </div>
            )}
            <div className="grid gap-12 lg:grid-cols-[minmax(0,1fr)_300px]">
              <div className="pt-4">
                {workspace && <ChatPanel key={workspace.id} workspaceId={workspace.id} hasKnowledge={stats.chunks > 0} onAsked={() => void refresh(workspace.id)} />}
              </div>
              <div className="lg:border-l lg:border-rule lg:pl-8">
                <div className="mb-8 flex border-b border-rule pb-6">
                  <Stat label="Notes" value={stats.documents} /><Stat label="Passages" value={stats.chunks} /><Stat label="Memories" value={stats.memories} />
                </div>
                <KnowledgePanel documents={documents} memories={memories} onDelete={demo ? undefined : (id) => workspace && void run(async () => { await api.remove(workspace.id, id); setNotice({ text: "Note deleted." }); })} />
              </div>
            </div>
          </div>
        </section>
      </div>

      {ingestOpen && (
        <Modal title="Add a note" close={() => setIngestOpen(false)}>
          <form onSubmit={ingest} className="space-y-4">
            <label className="block text-sm text-ink-soft">Title<input value={title} onChange={(e) => setTitle(e.target.value)} placeholder="Architecture decision record" className={field} /></label>
            <label className="block text-sm text-ink-soft">Content (markdown headings are used to split chunks)<textarea value={content} onChange={(e) => setContent(e.target.value)} rows={9} placeholder="Paste a README, meeting notes or decision record…" className={`${field} resize-none`} /></label>
            <button disabled={busy || !title.trim() || !content.trim()} className="flex w-full items-center justify-center gap-2 rounded-full bg-clay py-2.5 text-sm font-medium text-paper-card disabled:opacity-50">{busy ? <Loader2 className="h-4 w-4 animate-spin" /> : <Upload className="h-4 w-4" />}Index note</button>
          </form>
        </Modal>
      )}
      {searchOpen && (
        <Modal title="Search workspace" close={() => setSearchOpen(false)}>
          <div className="relative"><Search className="absolute left-3 top-3 h-4 w-4 text-ink-faint" /><input autoFocus value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Search decisions, docs, concepts…" className={`${field} mt-0 pl-9`} /></div>
          <div className="mt-3 max-h-72 space-y-2 overflow-y-auto">
            {hits.map((h, i) => (
              <div key={i} className="rounded border border-rule p-3"><p className="text-sm font-medium text-clay">{h.title}{h.heading ? ` › ${h.heading}` : ""}{h.matched_by && <span className="ml-2 rounded-full border border-rule px-2 py-0.5 text-[10px] font-normal uppercase tracking-wide text-ink-faint">{h.matched_by}</span>}</p><p className="mt-1 text-[13px] leading-relaxed text-ink-soft">{h.excerpt}</p></div>
            ))}
            {query.trim().length > 1 && !hits.length && <p className="py-6 text-center text-sm text-ink-faint">No matches in this workspace.</p>}
          </div>
        </Modal>
      )}
    </main>
  );
}
