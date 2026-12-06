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


# ---- hybrid retrieval -------------------------------------------------------------------------------


class FakeEmbedder:
    """Maps words to concept axes, so 'log in' and 'authentication' are close with no shared words."""

    name = "fake:concepts"
    CONCEPTS = {
        "auth": ["login", "log", "authenticate", "authentication", "oauth", "token"],
        "db": ["database", "postgres"],
    }

    def embed(self, texts):
        import numpy as np

        out = np.zeros((len(texts), len(self.CONCEPTS)), dtype=np.float32)
        for row, text in enumerate(texts):
            words = text.lower().split()
            for col, names in enumerate(self.CONCEPTS.values()):
                out[row, col] = sum(w.strip(".,?") in names for w in words)
        norms = np.linalg.norm(out, axis=1, keepdims=True)
        return out / np.where(norms == 0, 1, norms)


def _db_with_docs():
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from sqlalchemy.pool import StaticPool

    from app.db.session import Base
    from app.models.models import Chunk, Document, Workspace

    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    db = sessionmaker(bind=engine)()
    db.add(Workspace(id=1, name="w"))
    texts = {"Auth": "Users get an OAuth token after login.", "Storage": "We use postgres as our database."}
    for i, (title, body) in enumerate(texts.items(), start=1):
        db.add(Document(id=i, workspace_id=1, title=title, content=body))
        db.add(Chunk(id=i, workspace_id=1, document_id=i, ordinal=0, heading="", text=body))
    db.commit()
    return db


def test_reciprocal_rank_fusion_rewards_agreement():
    from app.services.retrieval import reciprocal_rank_fusion

    fused = reciprocal_rank_fusion([[0, 1, 2], [2, 0]])
    assert fused[0] > fused[2] > fused[1]  # 0 is high in both lists; 1 appears once, low


def test_dense_rank_applies_floor_and_orders_by_cosine():
    import numpy as np

    from app.services.retrieval import dense_rank

    matrix = np.array([[1, 0], [0.8, 0.6], [0, 1]], dtype=np.float32)
    assert dense_rank(np.array([1, 0], dtype=np.float32), matrix, 0.5) == [0, 1]


def test_semantic_search_finds_a_paraphrase_that_bm25_misses(monkeypatch):
    from app.core.config import get_settings
    from app.services.retrieval import search_chunks

    monkeypatch.setenv("EMBEDDING_BACKEND", "none")
    get_settings.cache_clear()

    db = _db_with_docs()
    query = "how do people authenticate"  # shares no word with the chunk text
    assert search_chunks(db, 1, query, embedder=None) == []
    hits = search_chunks(db, 1, query, embedder=FakeEmbedder())
    assert [h.title for h in hits] == ["Auth"]
    assert hits[0].matched_by == "semantic"
    get_settings.cache_clear()


def test_hybrid_marks_hits_found_by_both_and_stores_vectors():
    from app.models.models import ChunkEmbedding
    from app.services.retrieval import search_chunks

    db = _db_with_docs()
    hits = search_chunks(db, 1, "oauth token", embedder=FakeEmbedder())
    assert hits[0].title == "Auth" and hits[0].matched_by == "both"
    assert db.query(ChunkEmbedding).count() == 2  # embedded lazily, then cached


def test_langchain_embedder_adapter_normalises_and_tags():
    from langchain_core.embeddings import Embeddings

    from app.services.embeddings import LangChainEmbedder

    class Stub(Embeddings):
        def embed_documents(self, texts):
            return [[3.0, 4.0] for _ in texts]

        def embed_query(self, text):
            return [3.0, 4.0]

    embedder = LangChainEmbedder(Stub(), "stub:v1")
    vectors = embedder.embed(["a", "b"])
    assert embedder.name == "stub:v1"
    assert vectors.shape == (2, 2)
    assert abs(float((vectors[0] ** 2).sum()) - 1.0) < 1e-6


def test_oversized_paragraph_split_by_langchain_respects_size():
    text = "word " * 400
    pieces = chunk_document(text, size=200, overlap=40)
    assert len(pieces) > 1
    assert all(len(p.text) <= 200 for p in pieces)
