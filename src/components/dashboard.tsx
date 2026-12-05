"use client";

import { CheckCircle2, Database, FileUp, Loader2, Plus, Search, Sparkles, Upload, X } from "lucide-react";
import { FormEvent, useCallback, useEffect, useRef, useState } from "react";
import { api, ApiError, type DocumentItem, type Memory, type SearchHit, type Stats, type Workspace } from "@/lib/api";
import { ChatPanel } from "./chat-panel";
import { KnowledgePanel } from "./knowledge-panel";
import { Metric, Modal } from "./ui";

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

  return (
    <main className="grain min-h-screen bg-[#09090b] text-zinc-100">
      <div className="mx-auto flex min-h-screen max-w-[1480px]">
        <aside className="hidden w-60 shrink-0 flex-col border-r border-white/[.07] bg-[#101011]/85 px-3 py-5 md:flex">
          <div className="mb-9 flex items-center gap-2 px-2">
            <span className="grid h-7 w-7 place-items-center rounded-lg bg-gradient-to-br from-violet-400 to-violet-700"><Sparkles className="h-4 w-4" /></span>
            <span className="font-bold tracking-tight">orbit</span>
          </div>
          <button onClick={() => setSearchOpen(true)} className="mb-5 flex items-center gap-2 rounded-lg border border-white/[.08] bg-white/[.035] px-2.5 py-2 text-xs text-zinc-500">
            <Search className="h-3.5 w-3.5" /><span className="flex-1 text-left">Search everything</span><kbd className="mono text-[9px]">⌘ K</kbd>
          </button>
          <p className="mono px-2 pb-2 text-[9px] tracking-widest text-zinc-600">WORKSPACES</p>
          {workspaces.map((item) => (
            <button key={item.id} onClick={() => setWorkspace(item)} className={`mb-1 flex w-full items-center gap-2 rounded-lg px-2 py-2 text-xs ${workspace?.id === item.id ? "bg-white/[.09] text-white" : "text-zinc-500 hover:bg-white/[.04]"}`}>
              <span className="grid h-5 w-5 place-items-center rounded bg-violet-500 text-[8px] font-bold">{item.name.slice(0, 2).toUpperCase()}</span>{item.name}
            </button>
          ))}
          <button onClick={createWorkspace} className="flex items-center gap-2 px-2 py-2 text-xs text-zinc-500"><Plus className="h-3.5 w-3.5" /> New workspace</button>
          <div className="mt-auto rounded-lg border border-white/[.07] p-3 text-[11px] leading-relaxed text-zinc-500">
            Retrieval is BM25 keyword ranking over your chunks. Every answer lists the sources it was built from.
          </div>
        </aside>

        <section className="min-w-0 flex-1">
          <header className="flex h-16 items-center justify-between border-b border-white/[.07] px-5 md:px-8">
            <div className="text-xs text-zinc-500"><span>{workspace?.name ?? "Loading workspace"}</span><span className="mx-2">/</span><span className="text-zinc-300">Overview</span></div>
            <div className="flex items-center gap-2">
              <button onClick={loadSamples} disabled={busy || !workspace} className="flex items-center gap-2 rounded-lg border border-white/[.1] px-3 py-2 text-xs text-zinc-300 disabled:opacity-50"><Database className="h-3.5 w-3.5" />Load samples</button>
              <button onClick={() => fileInput.current?.click()} disabled={busy || !workspace} className="flex items-center gap-2 rounded-lg border border-white/[.1] px-3 py-2 text-xs text-zinc-300 disabled:opacity-50"><FileUp className="h-3.5 w-3.5" />Upload .md/.txt</button>
              <input ref={fileInput} type="file" accept=".md,.markdown,.txt,.rst" hidden onChange={(e) => { upload(e.target.files?.[0]); e.target.value = ""; }} aria-label="Upload file" />
              <button onClick={() => setIngestOpen(true)} disabled={!workspace} className="flex items-center gap-2 rounded-lg bg-zinc-100 px-3 py-2 text-xs font-bold text-zinc-900 disabled:opacity-50"><Plus className="h-3.5 w-3.5" />Add note</button>
            </div>
          </header>

          <div className="mx-auto max-w-6xl px-5 py-9 md:px-8">
            <p className="mono text-[10px] tracking-[.18em] text-violet-400">PERSISTENT CONTEXT FOR DEVELOPERS</p>
            <h1 className="mt-2 text-3xl font-bold tracking-[-.05em]">Your work, remembered.</h1>
            <p className="mt-1 text-sm text-zinc-500">Ingest notes, retrieve context, and get answers you can trace to a source.</p>
            {notice && (
              <div role={notice.error ? "alert" : "status"} className={`mt-5 flex items-center gap-2 rounded-lg border px-3 py-2 text-xs ${notice.error ? "border-rose-400/30 bg-rose-400/[.07] text-rose-200" : "border-violet-400/15 bg-violet-400/[.07] text-violet-200"}`}>
                {busy ? <Loader2 className="h-3.5 w-3.5 animate-spin" /> : <CheckCircle2 className="h-3.5 w-3.5" />}{notice.text}
                <button onClick={() => setNotice(null)} className="ml-auto" aria-label="Dismiss"><X className="h-3.5 w-3.5" /></button>
              </div>
            )}
            <div className="mt-8 grid gap-5 lg:grid-cols-[1.6fr_.9fr]">
              {workspace && <ChatPanel key={workspace.id} workspaceId={workspace.id} hasKnowledge={stats.chunks > 0} onAsked={() => void refresh(workspace.id)} />}
              <div className="space-y-5">
                <section className="panel rounded-xl p-5">
                  <h2 className="text-sm font-semibold">Knowledge health</h2>
                  <div className="mt-4 grid grid-cols-2 gap-3">
                    <Metric label="Sources" value={stats.documents} /><Metric label="Chunks" value={stats.chunks} />
                    <Metric label="Memories" value={stats.memories} /><Metric label="Messages" value={stats.messages} />
                  </div>
                </section>
                <KnowledgePanel documents={documents} memories={memories} onDelete={(id) => workspace && void run(async () => { await api.remove(workspace.id, id); setNotice({ text: "Source deleted." }); })} />
              </div>
            </div>
          </div>
        </section>
      </div>

      {ingestOpen && (
        <Modal title="Add a note" close={() => setIngestOpen(false)}>
          <form onSubmit={ingest} className="space-y-4">
            <label className="block text-xs text-zinc-400">Title<input value={title} onChange={(e) => setTitle(e.target.value)} placeholder="Architecture decision record" className="mt-1.5 w-full rounded-lg border border-white/[.1] bg-black/20 px-3 py-2 text-sm outline-none focus:border-violet-400/50" /></label>
            <label className="block text-xs text-zinc-400">Content (markdown headings are used to split chunks)<textarea value={content} onChange={(e) => setContent(e.target.value)} rows={9} placeholder="Paste a README, meeting notes or decision record…" className="mt-1.5 w-full resize-none rounded-lg border border-white/[.1] bg-black/20 px-3 py-2 text-sm outline-none focus:border-violet-400/50" /></label>
            <button disabled={busy || !title.trim() || !content.trim()} className="flex w-full items-center justify-center gap-2 rounded-lg bg-violet-500 py-2.5 text-xs font-bold disabled:opacity-50">{busy ? <Loader2 className="h-4 w-4 animate-spin" /> : <Upload className="h-4 w-4" />}Index note</button>
          </form>
        </Modal>
      )}
      {searchOpen && (
        <Modal title="Search workspace" close={() => setSearchOpen(false)}>
          <div className="relative"><Search className="absolute left-3 top-3 h-4 w-4 text-zinc-500" /><input autoFocus value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Search decisions, docs, concepts…" className="w-full rounded-lg border border-white/[.1] bg-black/20 py-2.5 pl-9 pr-3 text-sm outline-none" /></div>
          <div className="mt-3 max-h-72 space-y-2 overflow-y-auto">
            {hits.map((h, i) => (
              <div key={i} className="rounded-lg border border-white/[.06] p-3"><p className="text-xs font-medium text-violet-200">{h.title}{h.heading ? ` › ${h.heading}` : ""}</p><p className="mt-1 text-[11px] leading-relaxed text-zinc-500">{h.excerpt}</p></div>
            ))}
            {query.trim().length > 1 && !hits.length && <p className="py-6 text-center text-xs text-zinc-500">No keyword matches in this workspace.</p>}
          </div>
        </Modal>
      )}
    </main>
  );
}
