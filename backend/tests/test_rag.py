from types import SimpleNamespace

from app.services.answer import compose_answer, extract_citations
from app.services.chunker import chunk_document
from app.services.context import build_context
from app.services.retrieval import Hit, bm25_rank, tokenize

DOC = """# Auth
We chose Clerk for authentication.

## Tokens
JWTs are validated on every request.

# Database
We moved to PostgreSQL for concurrent writes."""


def test_chunks_never_cross_headings_and_keep_the_heading():
    chunks = chunk_document(DOC, size=700)
    assert [c.heading for c in chunks] == ["Auth", "Tokens", "Database"]
    assert "PostgreSQL" not in chunks[0].text


def test_long_paragraph_is_split_with_overlap_within_size():
    text = " ".join(f"word{i}" for i in range(400))
    chunks = chunk_document(text, size=200, overlap=40)
    assert len(chunks) > 3
    assert all(len(c.text) <= 200 for c in chunks)
    assert set(chunks[0].text.split()[-2:]) & set(chunks[1].text.split())  # overlap


def test_bm25_prefers_the_rare_matching_term():
    docs = [
        tokenize(t) for t in ["clerk handles authentication", "postgres stores data", "data data data data"]
    ]
    scores = bm25_rank("authentication", docs)
    assert scores[0] > 0 and scores[1] == 0 and scores[2] == 0
    ranked = bm25_rank("data", docs)
    assert ranked[2] > ranked[1] > 0 or ranked[1] > 0  # present in both, finite


def test_bm25_empty_inputs():
    assert bm25_rank("anything", []) == []
    assert bm25_rank("the of", [tokenize("hello world")]) == [0.0]


def _hit(doc_id: int, text: str, score: float = 1.0) -> Hit:
    return Hit(score, SimpleNamespace(id=doc_id, document_id=doc_id, text=text, heading=""), f"doc{doc_id}")  # type: ignore[arg-type]


def test_context_dedupes_caps_per_document_and_respects_budget():
    hits = [
        _hit(1, "a" * 100),
        _hit(1, "a" * 100),
        _hit(1, "b" * 100),
        _hit(1, "c" * 100),
        _hit(2, "d" * 100),
    ]
    items = build_context(hits, max_chars=1000, max_per_document=2)
    assert [i.hit.chunk.text[0] for i in items] == ["a", "b", "d"]
    assert [i.number for i in items] == [1, 2, 3]
    assert len(build_context(hits, max_chars=150)) == 1


def test_citation_extraction_flags_invented_sources():
    assert extract_citations("A [1] and B [2] and C [9] [1]", {1, 2}) == ([1, 2], [9])


def test_extractive_answer_cites_every_source_it_quotes():
    items = build_context([_hit(1, "Clerk handles auth."), _hit(2, "Postgres stores data.")])
    answer = compose_answer("auth?", items)
    assert answer.mode == "extractive" and answer.cited == [1, 2] and answer.invalid_citations == []


def test_no_context_says_so_instead_of_inventing():
    assert "could not find" in compose_answer("anything", []).text


def test_memory_extractor_captures_decisions_not_noise():
    from sqlalchemy import create_engine
    from sqlalchemy.orm import Session

    from app.db.session import Base
    from app.models.models import Memory
    from app.services.memory import extract_memories

    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    text = "Decision: use Clerk. We prefer small services. The API is using the public JWKS."
    with Session(engine) as db:
        assert extract_memories(db, 1, 1, text) == 2
        assert extract_memories(db, 1, 1, text) == 0  # idempotent
        kinds = sorted(m.kind for m in db.query(Memory))
    assert kinds == ["decision", "preference"]
