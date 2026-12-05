export type AnswerPart = { type: "text"; text: string } | { type: "cite"; number: number };

/** Split an answer into text and [n] citation markers so the UI can render them as chips. */
export function splitAnswer(text: string): AnswerPart[] {
  const parts: AnswerPart[] = [];
  let last = 0;
  for (const match of text.matchAll(/\[(\d+)\]/g)) {
    const index = match.index ?? 0;
    if (index > last) parts.push({ type: "text", text: text.slice(last, index) });
    parts.push({ type: "cite", number: Number(match[1]) });
    last = index + match[0].length;
  }
  if (last < text.length) parts.push({ type: "text", text: text.slice(last) });
  return parts;
}

export const MODE_LABEL = { claude: "Claude", openai: "OpenAI", extractive: "Extractive (no LLM key)" } as const;
