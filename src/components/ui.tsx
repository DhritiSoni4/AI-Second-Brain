"use client";

import { X } from "lucide-react";
import type { ReactNode } from "react";

export function Modal({ title, close, children }: { title: string; close: () => void; children: ReactNode }) {
  return (
    <div role="dialog" aria-label={title} className="fixed inset-0 z-50 grid place-items-center bg-black/70 p-4 backdrop-blur-sm" onClick={close}>
      <div className="w-full max-w-lg rounded-xl border border-white/[.12] bg-[#18181b] p-5 shadow-2xl" onClick={(e) => e.stopPropagation()}>
        <div className="mb-5 flex items-center justify-between">
          <h2 className="text-sm font-semibold">{title}</h2>
          <button onClick={close} aria-label="Close"><X className="h-4 w-4 text-zinc-500" /></button>
        </div>
        {children}
      </div>
    </div>
  );
}

export function Metric({ label, value }: { label: string; value: number }) {
  return (
    <div className="rounded-lg border border-white/[.07] bg-white/[.025] p-3">
      <p className="text-lg font-bold tracking-tight">{value}</p>
      <p className="mono mt-1 text-[8px] uppercase tracking-wider text-zinc-600">{label}</p>
    </div>
  );
}
