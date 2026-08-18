# Architecture

The monorepo contains `apps/web` (Next.js App Router), `apps/api` (FastAPI, SQLAlchemy and Alembic), and `services/worker` (independent collection process). PostgreSQL is the source of truth. The worker fetches source payloads, normalises them, applies an inexpensive title filter, and idempotently upserts jobs. The API only reads persisted data, ensuring job-feed latency never depends on an ATS or an LLM.

Greenhouse and Lever adapters share a `SourceJob` canonical form and `JobSourceAdapter` protocol. Add future ATS support by implementing that protocol; no downstream pipeline changes are required.
