"""Structure-aware chunking: split on markdown headings and paragraphs, then pack to a size budget."""

import re
from dataclasses import dataclass

HEADING = re.compile(r"^(#{1,6})\s+(.*)$")


@dataclass(frozen=True)
class TextChunk:
    text: str
    heading: str


def _sections(text: str) -> list[tuple[str, str]]:
    sections: list[tuple[str, list[str]]] = [("", [])]
    for line in text.replace("\r\n", "\n").split("\n"):
        match = HEADING.match(line)
        if match:
            sections.append((match.group(2).strip(), []))
        else:
            sections[-1][1].append(line)
    return [(h, "\n".join(lines).strip()) for h, lines in sections if "\n".join(lines).strip()]


def _split_long(paragraph: str, size: int, overlap: int) -> list[str]:
    words = paragraph.split()
    pieces, start = [], 0
    while start < len(words):
        end, length = start, 0
        while end < len(words) and length + len(words[end]) + 1 <= size:
            length += len(words[end]) + 1
            end += 1
        end = max(end, start + 1)
        pieces.append(" ".join(words[start:end]))
        if end >= len(words):
            break
        back, carried = end, 0
        while back > start + 1 and carried < overlap:
            back -= 1
            carried += len(words[back]) + 1
        start = back
    return pieces


def chunk_document(text: str, size: int = 700, overlap: int = 100) -> list[TextChunk]:
    """Chunks never cross a heading; paragraphs are packed together up to ``size`` characters."""
    chunks: list[TextChunk] = []
    for heading, body in _sections(text):
        current = ""
        for paragraph in (p.strip() for p in re.split(r"\n\s*\n", body)):
            paragraph = re.sub(r"\s+", " ", paragraph)
            if not paragraph:
                continue
            if len(paragraph) > size:
                if current:
                    chunks.append(TextChunk(current, heading))
                    current = ""
                chunks.extend(TextChunk(piece, heading) for piece in _split_long(paragraph, size, overlap))
            elif current and len(current) + len(paragraph) + 1 > size:
                chunks.append(TextChunk(current, heading))
                current = paragraph
            else:
                current = f"{current} {paragraph}".strip()
        if current:
            chunks.append(TextChunk(current, heading))
    return chunks


def chunk_text(text: str, size: int = 700, overlap: int = 100) -> list[str]:
    return [c.text for c in chunk_document(text, size, overlap)]
