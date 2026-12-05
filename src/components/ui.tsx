"use client";

import { X } from "lucide-react";
import type { ReactNode } from "react";

export function Modal({ title, close, children }: { title: string; close: () => void; children: ReactNode }) {
  return (
    <div role="dialog" aria-label={title} className="fixed inset-0 z-50 grid place-items-center bg-ink/40 p-4 backdrop-blur-[2px]" onClick={close}>
      <div className="fade-up w-full max-w-lg rounded-md border border-rule bg-paper-card p-6 shadow-[0_24px_60px_-20px_rgba(31,26,20,.45)]" onClick={(e) => e.stopPropagation()}>
        <div className="mb-5 flex items-center justify-between">
          <h2 className="display text-xl">{title}</h2>
          <button onClick={close} aria-label="Close"><X className="h-4 w-4 text-ink-faint" /></button>
        </div>
        {children}
      </div>
    </div>
  );
}

export function Stat({ label, value }: { label: string; value: number }) {
  return (
    <div className="flex-1 px-4 first:pl-0">
      <p className="display text-3xl leading-none">{value}</p>
      <p className="mono mt-1.5 text-[9px] uppercase tracking-[.14em] text-ink-faint">{label}</p>
    </div>
  );
}

export const field = "mt-1.5 w-full rounded border border-rule bg-paper px-3 py-2 text-sm text-ink outline-none placeholder:text-ink-faint focus:border-clay";
