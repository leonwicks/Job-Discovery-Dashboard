# Scout — Personal AI Job Discovery

A mobile-first dashboard that collects AI, machine-learning and data vacancies from configured Greenhouse, Lever, Ashby and Workable job boards. Python owns ingestion, filtering, enrichment and persistence; Next.js reads the versioned FastAPI REST API.

## Local setup

Prerequisites: Node 22+, Python 3.11+ (3.9 works for local development), and Docker Desktop for PostgreSQL.

1. Copy `.env.example` to `.env` and start the database: `docker compose up -d`.
2. Create a virtual environment and install API requirements: `python -m venv .venv; .\.venv\Scripts\activate; pip install -r apps/api/requirements.txt`.
3. Apply migrations: `cd apps/api; alembic upgrade head`.
4. Seed configured companies: `python scripts/seed.py`. This also disables obsolete sources for a configured company.
5. Run API: `uvicorn app.main:app --reload --port 8000`.
6. In another terminal, run web: `cd apps/web; npm install; npm run dev`.
7. Run a collection cycle: `python services/worker/worker.py` from repository root.

Open `http://localhost:3000`. The browser talks to FastAPI at `http://localhost:8000/api/v1`.

## Operations

`python services/worker/worker.py` runs a single scheduled-worker cycle. In production, invoke it from the platform scheduler. The refresh endpoint requires the `X-Admin-Key` header, set from `ADMIN_API_KEY`; it should be protected behind authentication at the deployment edge. Run an initial worker cycle after seeding—the web build itself never collects jobs.

## Deployment

Deploy `apps/web`, `apps/api`, and the worker as three processes, each with the same managed PostgreSQL `DATABASE_URL`. Run `alembic upgrade head` as a release task. Expose only the web/API over HTTPS; schedule the worker privately. Keep `OPENAI_API_KEY` and `ADMIN_API_KEY` in the deployment secret manager, never in source control.

Add companies in `infrastructure/seed-companies.yaml`, then rerun the seed command. Existing Greenhouse/Lever companies require no scraper changes. Add another source by implementing the `JobSourceAdapter` protocol and registering it in `ADAPTERS`.

For a no-cost hosted setup that works from a phone, follow [the free deployment guide](docs/free-deployment.md). It uses Render, Neon and GitHub Actions; the first visit after the API has been idle can take about a minute on Render's free tier.

Tests: `cd apps/api; pytest`. Frontend: `cd apps/web; npm run lint && npm run build`.

See [architecture](docs/architecture.md), [data model](docs/data-model.md), [job sources](docs/job-sources.md), and [AI enrichment](docs/ai-enrichment.md).
