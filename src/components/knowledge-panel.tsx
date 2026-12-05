"use client";

import { Brain, FileText, Trash2 } from "lucide-react";
import type { DocumentItem, Memory } from "@/lib/api";

export function KnowledgePanel({ documents, memories, onDelete }: { documents: DocumentItem[]; memories: Memory[]; onDelete: (id: number) => void }) {
  return (
    <section className="panel rounded-xl p-5" aria-label="Knowledge">
      <h2 className="text-sm font-semibold">Knowledge base</h2>
      {documents.length === 0 ? (
        <p className="mt-3 text-xs text-zinc-500">No sources yet.</p>
      ) : (
        <ul className="mt-3 space-y-1.5">
          {documents.map((d) => (
            <li key={d.id} className="group flex items-center gap-2 rounded-lg border border-white/[.06] px-2.5 py-2 text-xs">
              <FileText className="h-3.5 w-3.5 shrink-0 text-violet-300" />
              <span className="min-w-0 flex-1 truncate">{d.title}</span>
              <span className="mono text-[9px] uppercase text-zinc-600">{d.source_type}</span>
              <button onClick={() => onDelete(d.id)} aria-label={`Delete ${d.title}`} className="text-zinc-600 hover:text-rose-300"><Trash2 className="h-3.5 w-3.5" /></button>
            </li>
          ))}
        </ul>
      )}
      {memories.length > 0 && (
        <div className="mt-5 border-t border-white/[.07] pt-4">
          <p className="mono flex items-center gap-1.5 text-[9px] tracking-wider text-zinc-500"><Brain className="h-3 w-3" />EXTRACTED MEMORIES</p>
          <ul className="mt-2 space-y-1.5">
            {memories.slice(0, 6).map((m) => (
              <li key={m.id} className="text-[11px] leading-snug text-zinc-400"><span className="mono mr-1.5 rounded bg-violet-500/15 px-1 text-[8px] uppercase text-violet-300">{m.kind}</span>{m.content}</li>
            ))}
          </ul>
        </div>
      )}
    </section>
  );
}
