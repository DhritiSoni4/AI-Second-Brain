"use client";

import { Trash2 } from "lucide-react";
import type { DocumentItem, Memory } from "@/lib/api";

export function KnowledgePanel({ documents, memories, onDelete }: { documents: DocumentItem[]; memories: Memory[]; onDelete?: (id: number) => void }) {
  return (
    <div>
      <section aria-label="Knowledge">
        <h2 className="mono text-[10px] uppercase tracking-[.16em] text-ink-faint">Library</h2>
        {documents.length === 0 ? (
          <p className="mt-3 text-sm text-ink-faint">Nothing filed yet.</p>
        ) : (
          <ul className="mt-3 divide-y divide-rule border-y border-rule">
            {documents.map((d) => (
              <li key={d.id} className="flex items-center gap-3 py-2.5 text-sm">
                <span className="min-w-0 flex-1 truncate">{d.title}</span>
                <span className="mono text-[9px] uppercase text-ink-faint">{d.source_type}</span>
                {onDelete && <button onClick={() => onDelete(d.id)} aria-label={`Delete ${d.title}`} className="text-ink-faint hover:text-clay"><Trash2 className="h-3.5 w-3.5" /></button>}
              </li>
            ))}
          </ul>
        )}
      </section>
      {memories.length > 0 && (
        <section className="mt-8" aria-label="Memories">
          <h2 className="mono text-[10px] uppercase tracking-[.16em] text-ink-faint">Remembered</h2>
          <ul className="mt-3 space-y-3">
            {memories.slice(0, 6).map((m) => (
              <li key={m.id} className={`rounded-sm border-l-2 px-3 py-1.5 text-[13px] leading-snug ${m.kind === "decision" ? "border-clay bg-clay-soft/50" : "border-moss bg-moss-soft/60"}`}>
                <span className="mono mb-0.5 block text-[9px] uppercase tracking-wider text-ink-faint">{m.kind}</span>{m.content}
              </li>
            ))}
          </ul>
        </section>
      )}
    </div>
  );
}
