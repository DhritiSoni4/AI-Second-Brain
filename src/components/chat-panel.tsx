"use client";

import { Bot, FileText, Loader2, Send } from "lucide-react";
import { FormEvent, useRef, useState } from "react";
import { api, ApiError, type ChatResult } from "@/lib/api";
import { MODE_LABEL, splitAnswer } from "@/lib/answer";

type Turn = { question: string; result?: ChatResult; error?: string };

const SUGGESTIONS = ["Why did we choose Clerk?", "Why did we migrate to PostgreSQL?", "What went wrong in the March release?"];

function AnswerText({ result }: { result: ChatResult }) {
  return (
    <p className="whitespace-pre-wrap leading-relaxed">
      {splitAnswer(result.answer).map((part, i) =>
        part.type === "text" ? (
          <span key={i}>{part.text}</span>
        ) : (
          <a key={i} href={`#source-${part.number}`} className="mx-0.5 rounded bg-violet-400/20 px-1 text-[10px] font-semibold text-violet-200 no-underline">
            {part.number}
          </a>
        ),
      )}
    </p>
  );
}

export function ChatPanel({ workspaceId, onAsked, hasKnowledge }: { workspaceId: number; onAsked: () => void; hasKnowledge: boolean }) {
  const [turns, setTurns] = useState<Turn[]>([]);
  const [question, setQuestion] = useState("");
  const [busy, setBusy] = useState(false);
  const end = useRef<HTMLDivElement>(null);

  async function ask(event?: FormEvent, preset?: string) {
    event?.preventDefault();
    const text = (preset ?? question).trim();
    if (!text || busy) return;
    setQuestion("");
    setBusy(true);
    setTurns((t) => [...t, { question: text }]);
    try {
      const result = await api.chat(workspaceId, text);
      setTurns((t) => t.map((turn, i) => (i === t.length - 1 ? { ...turn, result } : turn)));
      onAsked();
    } catch (error) {
      const message = error instanceof ApiError ? error.message : "Something went wrong.";
      setTurns((t) => t.map((turn, i) => (i === t.length - 1 ? { ...turn, error: message } : turn)));
    } finally {
      setBusy(false);
      setTimeout(() => end.current?.scrollIntoView({ behavior: "smooth" }), 50);
    }
  }

  return (
    <section className="panel rounded-xl p-5" aria-label="Ask Orbit">
      <div className="mb-4 flex items-center gap-2">
        <span className="grid h-6 w-6 place-items-center rounded bg-violet-500/15 text-violet-300"><Bot className="h-3.5 w-3.5" /></span>
        <span className="text-sm font-semibold">Ask Orbit</span>
        <span className="mono rounded bg-white/[.06] px-1.5 py-0.5 text-[9px] text-zinc-500">BM25 RETRIEVAL · CITED</span>
      </div>

      {turns.length === 0 ? (
        <div>
          <h2 className="max-w-xl text-xl font-semibold tracking-tight">Ask a question grounded in your <span className="text-violet-300">workspace knowledge.</span></h2>
          {!hasKnowledge && <p className="mt-2 text-xs text-amber-200/80">This workspace is empty. Load the sample knowledge or add a note first.</p>}
          <div className="mt-4 flex flex-wrap gap-2">
            {SUGGESTIONS.map((q) => (
              <button key={q} onClick={() => ask(undefined, q)} className="rounded-full border border-white/[.09] px-3 py-1.5 text-[11px] text-zinc-400 hover:border-violet-400/40">{q}</button>
            ))}
          </div>
        </div>
      ) : (
        <div className="max-h-[460px] space-y-4 overflow-y-auto pr-1">
          {turns.map((turn, i) => (
            <div key={i} className="space-y-2 text-xs">
              <div className="ml-12 rounded-lg bg-white/[.07] px-3 py-2.5 text-zinc-300">{turn.question}</div>
              {turn.error && <div role="alert" className="mr-5 rounded-lg border border-rose-400/30 bg-rose-400/[.06] px-3 py-2.5 text-rose-200">{turn.error}</div>}
              {turn.result && (
                <div className="mr-5 rounded-lg border border-violet-400/10 bg-violet-500/[.06] px-3 py-3 text-zinc-200">
                  <AnswerText result={turn.result} />
                  <p className="mono mt-2 text-[9px] text-zinc-500">ANSWERED BY {MODE_LABEL[turn.result.mode].toUpperCase()}</p>
                  {turn.result.citations.length > 0 && (
                    <div className="mt-3 border-t border-white/[.08] pt-2">
                      <p className="mono text-[9px] tracking-wider text-zinc-500">RETRIEVED SOURCES</p>
                      {turn.result.citations.map((c) => (
                        <div key={c.chunk_id} id={`source-${c.number}`} className={`mt-1.5 flex gap-2 text-[10px] ${c.cited ? "" : "opacity-60"}`}>
                          <FileText className="mt-0.5 h-3 w-3 shrink-0 text-violet-300" />
                          <span>
                            <b className="font-medium text-violet-200">[{c.number}] {c.title}{c.heading ? ` › ${c.heading}` : ""}</b>
                            <span className="text-zinc-500"> — {c.excerpt}</span>
                          </span>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              )}
            </div>
          ))}
          {busy && <div className="flex items-center gap-2 text-xs text-violet-300"><Loader2 className="h-3.5 w-3.5 animate-spin" />Retrieving relevant context…</div>}
          <div ref={end} />
        </div>
      )}

      <form onSubmit={ask} className="mt-5 flex rounded-lg border border-white/[.1] bg-[#0d0d0f] p-1.5 focus-within:border-violet-400/50">
        <input aria-label="Question" value={question} onChange={(e) => setQuestion(e.target.value)} placeholder="Ask about your work..." className="h-8 min-w-0 flex-1 bg-transparent px-2 text-xs outline-none placeholder:text-zinc-600" />
        <button disabled={busy} aria-label="Send" className="grid h-8 w-8 place-items-center rounded-md bg-violet-500 disabled:opacity-50"><Send className="h-3.5 w-3.5" /></button>
      </form>
    </section>
  );
}
