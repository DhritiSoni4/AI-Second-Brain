"""Sample developer knowledge so a fresh install can be demoed without typing anything."""

SAMPLES: list[tuple[str, str]] = [
    (
        "Auth decision record",
        """# Authentication
Decision: we chose Clerk for authentication instead of building our own sessions. Clerk handles OAuth, magic links and MFA, which saved roughly two weeks of work.

## Token handling
The FastAPI backend validates the Clerk JWT on every request using the public JWKS. We do not store passwords anywhere. Sessions expire after 7 days of inactivity.

## Why not NextAuth
NextAuth would have tied the session logic to the frontend. Our mobile client also needs the same identity, so a hosted provider was simpler.""",
    ),
    (
        "Database migration to PostgreSQL",
        """# Why we migrated from SQLite to PostgreSQL
SQLite was fine for the prototype but writes were serialized and we needed concurrent ingestion workers. We decided to move to PostgreSQL 16 in March.

## Migration plan
Alembic manages schema changes. We dual-wrote for one week, then switched reads. Full-text search uses PostgreSQL tsvector, and we plan to add pgvector for embeddings later.

## Gotchas
Boolean columns were stored as integers in SQLite, so the backfill script casts them explicitly. Connection pooling is capped at 20 per instance.""",
    ),
    (
        "API architecture overview",
        """# API architecture
The backend is a FastAPI service with three layers: routes, services and repositories. Routes only validate input; business logic lives in services.

## Background work
Document ingestion runs in a worker queue so uploads return immediately. Each job chunks the document, indexes it and extracts decisions as long-term memories.

## Deployment
Docker images are built in CI and deployed to Railway. The frontend is a Next.js app on Vercel. We prefer small services behind a single public API gateway.""",
    ),
    (
        "Retro: March release",
        """# Release retrospective
What went well: the new ingestion pipeline cut upload latency from 4s to 300ms.

What went wrong: a missing index on the chunks table slowed search to several seconds under load. We fixed it by indexing workspace_id and document_id.

Action items: add load tests before each release, and prefer feature flags for risky changes.""",
    ),
]
