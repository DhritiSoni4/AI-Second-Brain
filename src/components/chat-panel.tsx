"use client";

import { ArrowUp, Loader2 } from "lucide-react";
import { FormEvent, useRef, useState } from "react";
import { api, ApiError, type ChatResult } from "@/lib/api";
import { MODE_LABEL, splitAnswer } from "@/lib/answer";

type Turn = { question: string; result?: ChatResult; error?: string };

const SUGGESTIONS = ["Why did we choose Clerk?", "Why did we migrate to PostgreSQL?", "What went wrong in the March release?"];

function AnswerText({ result }: { result: ChatResult }) {
  return (
    <p className="whitespace-pre-wrap text-[15px] leading-7 text-ink">
      {splitAnswer(result.answer).map((part, i) =>
        part.type === "text" ? (
          <span key={i}>{part.text}</span>
        ) : (
          <a key={i} href={`#source-${part.number}`} className="mono relative -top-1 mx-px rounded-sm bg-clay-soft px-1 text-[10px] font-medium text-clay no-underline hover:bg-clay hover:text-paper-card">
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
    <section aria-label="Ask Orbit">
      {turns.length === 0 ? (
        <div className="fade-up">
          <h2 className="display max-w-xl text-4xl leading-[1.1] md:text-5xl">
            What did we decide, <em className="text-clay">and why?</em>
          </h2>
          <p className="mt-4 max-w-lg text-[15px] leading-7 text-ink-soft">
            Ask in plain words. Orbit searches your notes, then answers with numbered footnotes you can check.
          </p>
          {!hasKnowledge && <p className="mt-3 text-sm text-clay">Your library is empty. Load the samples or add a note to begin.</p>}
          <div className="mt-6 flex flex-wrap gap-2">
            {SUGGESTIONS.map((q) => (
              <button key={q} onClick={() => ask(undefined, q)} className="rounded-full border border-rule bg-paper-card px-4 py-2 text-sm text-ink-soft hover:border-clay hover:text-clay">{q}</button>
            ))}
          </div>
        </div>
      ) : (
        <div className="space-y-10">
          {turns.map((turn, i) => (
            <article key={i} className="fade-up">
              <h3 className="display text-2xl leading-snug">{turn.question}</h3>
              {turn.error && <p role="alert" className="mt-3 rounded border border-clay/40 bg-clay-soft px-3 py-2 text-sm text-clay">{turn.error}</p>}
              {turn.result && (
                <div className="mt-4">
                  <AnswerText result={turn.result} />
                  <p className="mono mt-3 text-[10px] uppercase tracking-[.12em] text-ink-faint">Answered by {MODE_LABEL[turn.result.mode]}</p>
                  {turn.result.citations.length > 0 && (
                    <ol className="mt-5 space-y-3 border-t border-rule pt-4">
                      {turn.result.citations.map((c) => (
                        <li key={c.chunk_id} id={`source-${c.number}`} className={`flex gap-3 scroll-mt-24 ${c.cited ? "" : "opacity-50"}`}>
                          <span className="mono mt-0.5 text-[11px] text-clay">{c.number}</span>
                          <div className="min-w-0">
                            <p className="text-sm font-medium">{c.title}{c.heading && <span className="font-normal text-ink-faint"> · {c.heading}</span>}</p>
                            <p className="mt-0.5 text-[13px] leading-relaxed text-ink-soft">{c.excerpt}</p>
                          </div>
                        </li>
                      ))}
                    </ol>
                  )}
                </div>
              )}
              {!turn.result && !turn.error && busy && i === turns.length - 1 && (
                <p className="mt-4 flex items-center gap-2 text-sm text-ink-soft"><Loader2 className="h-4 w-4 animate-spin text-clay" />Reading your notes…</p>
              )}
            </article>
          ))}
          <div ref={end} />
        </div>
      )}

      <form onSubmit={ask} className="mt-10 flex items-center rounded-full border border-ink/80 bg-paper-card py-1.5 pl-5 pr-1.5 shadow-[3px_3px_0_0_#1f1a14] focus-within:border-clay focus-within:shadow-[3px_3px_0_0_#b4492b]">
        <input aria-label="Question" value={question} onChange={(e) => setQuestion(e.target.value)} placeholder="Ask your notes anything…" className="h-10 min-w-0 flex-1 bg-transparent text-[15px] outline-none placeholder:text-ink-faint" />
        <button disabled={busy} aria-label="Send" className="grid h-10 w-10 place-items-center rounded-full bg-ink text-paper disabled:opacity-40"><ArrowUp className="h-4 w-4" /></button>
      </form>
    </section>
  );
}
