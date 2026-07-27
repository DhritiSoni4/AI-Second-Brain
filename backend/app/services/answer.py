from openai import OpenAI
from app.core.config import get_settings


def compose_answer(question: str, retrieved: list[tuple[float, object, str]]) -> str:
    if not retrieved:
        return "I could not find relevant knowledge in this workspace yet. Add a note or upload a text document, then ask again."
    context = "\n\n".join(f"[{i + 1}] {title}: {chunk.text}" for i, (_, chunk, title) in enumerate(retrieved))
    settings = get_settings()
    if settings.openai_api_key:
        client = OpenAI(api_key=settings.openai_api_key)
        response = client.chat.completions.create(
            model=settings.openai_model,
            messages=[{"role": "system", "content": "Answer only from the supplied context. Cite sources as [1], [2]. If context is insufficient, say so."}, {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"}],
            temperature=0.2,
        )
        return response.choices[0].message.content or "No answer generated."
    snippets = "\n".join(f"[{i + 1}] {chunk.text[:340]}" for i, (_, chunk, _) in enumerate(retrieved[:3]))
    return f"Here is the most relevant context for “{question}”:\n\n{snippets}\n\nConfigure OPENAI_API_KEY for synthesized AI answers grounded in these citations."
