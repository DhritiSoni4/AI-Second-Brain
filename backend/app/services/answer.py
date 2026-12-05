"""Answer generation with citation checking. Uses Claude or OpenAI if a key is set, else extractive mode."""

import re
from dataclasses import dataclass

from app.core.config import get_settings
from app.services.context import ContextItem, render_context

SYSTEM = (
    "Answer only from the numbered context. Cite every claim with its source number like [1]. "
    "If the context does not contain the answer, say you could not find it. Be concise."
)
NOT_FOUND = (
    "I could not find relevant knowledge in this workspace yet. "
    "Add a note or upload a document, then ask again."
)


@dataclass(frozen=True)
class Answer:
    text: str
    mode: str  # "claude" | "openai" | "extractive"
    cited: list[int]
    invalid_citations: list[int]


def extract_citations(text: str, valid: set[int]) -> tuple[list[int], list[int]]:
    """Return (cited numbers in order, citation numbers that point at nothing)."""
    cited, invalid = [], []
    for raw in re.findall(r"\[(\d+)\]", text):
        n = int(raw)
        bucket = cited if n in valid else invalid
        if n not in bucket:
            bucket.append(n)
    return cited, invalid


def _extractive(items: list[ContextItem]) -> str:
    return "\n\n".join(f"{i.hit.chunk.text[:360]} [{i.number}]" for i in items[:3])


def _call_llm(question: str, items: list[ContextItem]) -> tuple[str, str] | None:
    settings = get_settings()
    prompt = f"Context:\n{render_context(items)}\n\nQuestion: {question}"
    if settings.anthropic_api_key:
        from anthropic import Anthropic

        reply = Anthropic(api_key=settings.anthropic_api_key).messages.create(
            model=settings.anthropic_model,
            max_tokens=700,
            system=SYSTEM,
            messages=[{"role": "user", "content": prompt}],
        )
        return "".join(b.text for b in reply.content if b.type == "text"), "claude"
    if settings.openai_api_key:
        from openai import OpenAI

        response = OpenAI(api_key=settings.openai_api_key).chat.completions.create(
            model=settings.openai_model,
            messages=[{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}],
            temperature=0.2,
        )
        return response.choices[0].message.content or "", "openai"
    return None


def compose_answer(question: str, items: list[ContextItem]) -> Answer:
    if not items:
        return Answer(NOT_FOUND, "extractive", [], [])
    valid = {i.number for i in items}
    generated = _call_llm(question, items)
    if generated is None:
        text, mode = _extractive(items), "extractive"
    else:
        text, mode = generated
    cited, invalid = extract_citations(text, valid)
    if invalid:  # strip markers that point at no retrieved source
        text = re.sub(r"\[(\d+)\]", lambda m: m.group(0) if int(m.group(1)) in valid else "", text)
    return Answer(text.strip(), mode, cited, invalid)
