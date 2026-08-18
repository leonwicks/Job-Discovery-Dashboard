# Free deployment

This project is ready for a no-cost hobby deployment using Render for the web
app and API, Neon for PostgreSQL, and GitHub Actions for the scheduled job
collector.

## One-time setup

1. Create a free Neon project and copy its pooled PostgreSQL connection string.
   It must start with `postgresql+psycopg://`; if Neon supplies a standard
   `postgresql://` URL, change only that prefix to `postgresql+psycopg://`.
2. In Render, create a new Blueprint from this GitHub repository. Render reads
   `render.yaml` and creates the API and web services. Choose the **Free**
   instance type for both services.
3. In the API service's environment settings, set `DATABASE_URL` to the Neon
   connection string. Optionally set `OPENAI_API_KEY` to enable AI enrichment.
4. Once Render assigns URLs, confirm both service names match the names in
   `render.yaml`. If Render asks you to change a name, update the two public
   URLs in that file and redeploy:
   - `NEXT_PUBLIC_API_URL` must be the API service URL followed by `/api/v1`.
   - `CORS_ORIGINS` must be the web service URL.
5. In GitHub repository settings, add a `DATABASE_URL` Actions secret with the
   same Neon connection string. Add `OPENAI_API_KEY` only if you want AI
   enrichment. Run the **Collect job listings** workflow once to populate the
   initial feed; it then runs every six hours.

Open the Render web service URL on your phone and optionally add it to your
home screen. The included web manifest lets mobile browsers treat it like an
app.

## Free-tier behaviour

This setup has no subscription cost for a personal, low-traffic dashboard.
Render's free services sleep after inactivity, so the first visit after a gap
can take about a minute. Neon and GitHub Actions also have free-tier usage
limits; keep an eye on their usage pages if the dashboard becomes heavily used.
