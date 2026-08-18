# Phase 1 Engineering Brief — Personal AI Job Discovery Dashboard

## 1. Project overview

Build the first production-quality version of a personal web application for discovering, reviewing and filtering relevant job vacancies.

The application is intended for a single user who is primarily searching for:

* Artificial Intelligence Engineer roles
* Machine Learning Engineer roles
* Data Scientist roles
* Closely related roles where relevant

The problem being solved is that conventional job boards contain too much irrelevant information and make it difficult to quickly understand:

* what a company does;
* what a role actually involves;
* what the candidate would be expected to do;
* what skills and experience are required;
* whether the job belongs to an industry the user is interested in;
* where the original application can be submitted.

The Phase 1 application should automatically collect jobs from a configurable set of target companies, enrich those jobs using an LLM, store the structured information, and present them through a fast, mobile-first dashboard.

The application should be architected so later phases can add:

* personalised relevance scoring;
* preferred/excluded companies;
* preferred/excluded industries;
* CV matching;
* learned recommendations;
* job-board-wide discovery;
* semantic search;
* AI agents;
* application tracking;
* notifications.

**Do not implement those Phase 2+ features unless specifically required by this document.**

---

# 2. Primary Phase 1 objective

The successful Phase 1 user journey is:

1. The system automatically retrieves current vacancies from configured companies.
2. Relevant AI/ML/Data roles are identified.
3. Raw job advertisements are stored.
4. Each job is processed by an LLM.
5. The LLM converts the advertisement into predictable structured data.
6. The company is classified into an industry.
7. The dashboard displays the resulting vacancies.
8. The user can quickly browse jobs on a phone.
9. The user can filter the jobs.
10. The user can open a job and see a concise summary.
11. The user can click through to the original application page.

The main measure of success is:

> **The user should be able to understand whether a vacancy is worth investigating within approximately 10–20 seconds of opening it.**

---

# 3. Phase 1 scope

Phase 1 must include:

### Job ingestion

Support job retrieval from:

1. Greenhouse-hosted job boards
2. Lever-hosted job boards

The architecture must make additional sources easy to add later.

Do not build the ingestion pipeline around LinkedIn scraping.

### Company configuration

Maintain a configurable list of companies whose vacancies should be retrieved.

The initial system should comfortably support at least 20–50 configured companies.

Adding a Greenhouse or Lever company should require configuration/data changes rather than writing a new scraper.

### Relevant-role identification

The application should retain jobs likely to fall within:

* Artificial Intelligence
* Machine Learning
* Data Science
* Applied AI
* Applied Machine Learning
* ML Platform / ML Infrastructure
* Research Engineering where applied ML/AI is significant
* Applied Scientist roles where relevant

It should avoid obviously unrelated jobs.

### AI enrichment

For each relevant job, extract:

* concise job summary;
* responsibilities;
* essential requirements;
* preferred/desirable requirements;
* skills/technologies;
* seniority;
* role family;
* location;
* remote/hybrid/onsite status;
* salary where stated;
* company description where enough information is available;
* industry;
* sub-industry where appropriate.

### Dashboard

Provide:

* job feed;
* filters;
* sorting;
* job-detail view;
* company summary;
* role summary;
* responsibilities;
* requirements;
* application link.

### Persistence

All job and enrichment data must be stored in PostgreSQL.

### Deployment readiness

The app must be deployable as an internet-accessible web application and designed primarily around mobile usage.

---

# 4. Explicit non-goals for Phase 1

Do NOT implement:

* LinkedIn scraping;
* Indeed scraping;
* automated job applications;
* CV tailoring;
* CV/job compatibility scoring;
* user-specific recommendation models;
* feedback-trained ranking;
* embeddings/vector search;
* conversational search;
* browser extension;
* multiple user accounts;
* recruiter outreach;
* application tracking;
* push notifications;
* email notifications;
* native iOS/Android apps;
* autonomous agents researching every company;
* elaborate orchestration frameworks;
* microservices beyond what is necessary;
* Kubernetes.

Do not add speculative complexity merely because it might be useful later.

Design extension points for these features, but do not implement them.

---

# 5. Technology architecture

Use the following architecture unless there is a strong technical reason to deviate.

## Frontend

Use:

* Next.js
* TypeScript
* React
* Tailwind CSS
* a high-quality accessible component library such as shadcn/ui
* responsive/mobile-first design

Use the current stable versions available at implementation time and pin dependencies.

The application should use the Next.js App Router.

The frontend will eventually be installable/usable like a mobile web application, so structure it in a PWA-compatible way.

PWA installation itself is desirable but not a hard blocker for Phase 1.

---

## Backend

Use:

* Python
* FastAPI
* Pydantic
* SQLAlchemy
* Alembic

Python should own:

* job ingestion;
* source adapters;
* HTML/text cleaning;
* job classification;
* LLM enrichment;
* scheduled processing;
* database-side business logic.

FastAPI should expose REST endpoints consumed by the Next.js application.

---

## Database

Use PostgreSQL.

Use a managed PostgreSQL provider when deployed.

Database migrations must be managed using Alembic.

Do not use SQLite as the production database.

---

## Background processing

Create a dedicated Python worker process.

Responsibilities:

* poll configured job sources;
* identify newly discovered jobs;
* process jobs requiring enrichment;
* retry failed processing;
* mark jobs no longer available where this can be reliably established.

For Phase 1, avoid introducing Kafka, RabbitMQ or other heavyweight infrastructure.

A database-backed task/state model plus scheduled worker is sufficient.

The architecture should nevertheless allow migration to a dedicated task queue later.

---

## AI provider

Abstract AI calls behind an internal service interface.

For example:

```python
class AIEnrichmentService:
    async def enrich_job(self, job: RawJob) -> JobEnrichment:
        ...
```

Do not scatter direct LLM API calls throughout the codebase.

Initial implementation may use a major LLM API provider that supports reliable schema-constrained/structured output.

Provider-specific details should be contained in the AI service implementation.

Environment variables must be used for credentials.

---

# 6. Repository structure

Use a monorepo.

Recommended structure:

```text
job-discovery/
│
├── apps/
│   ├── web/
│   │   ├── app/
│   │   ├── components/
│   │   ├── lib/
│   │   ├── public/
│   │   └── ...
│   │
│   └── api/
│       └── ...
│
├── services/
│   └── worker/
│
├── packages/
│   └── shared/
│
├── infrastructure/
│
├── docs/
│
├── docker-compose.yml
├── .env.example
├── README.md
└── ...
```

A different sensible monorepo layout is acceptable, but maintain clear separation between:

* frontend;
* API;
* ingestion;
* AI enrichment;
* persistence;
* shared schemas/configuration.

---

# 7. Core domain model

The system should separate the following concepts.

## Company

Represents a unique employer.

Suggested fields:

```text
id
name
slug
website_url
careers_url
industry
sub_industry
company_summary
logo_url
created_at
updated_at
```

Additional useful metadata:

```text
ai_enrichment_status
ai_enriched_at
```

Industry classifications should belong primarily to the company rather than being independently regenerated for every vacancy.

---

# 8. Company source

A company can have one or more job sources.

Suggested fields:

```text
id
company_id
source_type
source_identifier
source_url
enabled
last_checked_at
last_successful_check_at
last_error
created_at
updated_at
```

`source_type` should initially support:

```text
greenhouse
lever
```

Example conceptual configuration:

```json
{
    "company": "Example Company",
    "source_type": "greenhouse",
    "source_identifier": "examplecompany"
}
```

Source configuration should live in the database or a seedable configuration system.

Do not hard-code individual companies inside scraper classes.

---

# 9. Job

Create a canonical representation independent of the source.

Suggested fields:

```text
id

company_id

source_type
source_job_id
source_url
application_url

title
title_normalised

location_raw
location_normalised
country
city

workplace_type

salary_raw
salary_min
salary_max
salary_currency
salary_period

raw_description
clean_description

date_posted
date_discovered
last_seen_at

status

role_family
seniority

job_summary

responsibilities
essential_requirements
preferred_requirements
skills

ai_enrichment_status
ai_enriched_at
ai_model
ai_schema_version

content_hash

created_at
updated_at
```

Use appropriate PostgreSQL JSON/array representations for structured list fields.

---

# 10. Job status

At minimum support:

```text
active
closed
unknown
```

Newly discovered jobs default to:

```text
active
```

Do not delete closed jobs.

Historical data will be useful later.

---

# 11. Enrichment status

At minimum:

```text
pending
processing
completed
failed
```

Store:

```text
enrichment_attempt_count
last_enrichment_error
```

Failed enrichment must not cause the job itself to disappear from the application.

---

# 12. Deduplication

Every ingestion cycle must be idempotent.

The same source vacancy must not produce duplicate database rows.

Primary source deduplication should use:

```text
source_type
source_job_id
```

with an appropriate unique constraint.

Also calculate a content hash from stable vacancy content so updates can be detected.

For example:

```text
title
company
location
description
```

When a source job already exists:

* update `last_seen_at`;
* update source fields if necessary;
* compare content hashes;
* if meaningful job content has changed, update the stored content and queue re-enrichment.

Cross-source fuzzy deduplication is out of scope for Phase 1.

---

# 13. Source adapter interface

Define a standard interface similar to:

```python
class JobSourceAdapter(Protocol):

    async def fetch_jobs(
        self,
        source: CompanySource
    ) -> list[SourceJob]:
        ...
```

Implement:

```text
GreenhouseAdapter
LeverAdapter
```

The remainder of the ingestion pipeline must not care where a vacancy came from.

A future developer should be able to implement:

```text
WorkdayAdapter
AshbyAdapter
GenericCareersPageAdapter
```

without rewriting the pipeline.

---

# 14. Ingestion workflow

Implement the following workflow:

```text
Scheduler
   │
   ▼
Load enabled company sources
   │
   ▼
Fetch jobs
   │
   ▼
Normalise source payload
   │
   ▼
Identify relevant candidate jobs
   │
   ▼
Upsert into PostgreSQL
   │
   ▼
Queue unprocessed/changed jobs
   │
   ▼
AI enrichment
   │
   ▼
Persist structured enrichment
```

Each stage should be independently testable.

---

# 15. Initial job relevance filter

Do not send every vacancy from every company to the LLM.

Implement a cheap initial filtering layer.

Use:

* normalised job title;
* configurable inclusion terms;
* configurable exclusion terms.

Initial inclusion concepts should cover titles containing combinations/variants of:

```text
AI
Artificial Intelligence
Machine Learning
ML
Data Scientist
Data Science
Applied Scientist
Applied AI
Research Engineer
ML Engineer
Machine Learning Engineer
AI Engineer
MLOps
ML Platform
ML Infrastructure
```

Be careful with generic terms such as:

```text
Data
Engineer
Research
```

because they generate excessive false positives.

Allow inclusion/exclusion patterns to be adjusted through configuration.

False positives are preferable to significant false negatives at this stage.

The LLM can subsequently classify borderline roles.

---

# 16. Role taxonomy

Use a constrained role taxonomy.

Initial supported values:

```text
ai_engineer
machine_learning_engineer
data_scientist
applied_scientist
research_engineer
ml_platform_engineer
mlops_engineer
other_relevant
not_relevant
```

This field must come from a controlled enum rather than arbitrary LLM text.

---

# 17. Seniority taxonomy

Use:

```text
intern
graduate
junior
mid
senior
staff
principal
lead
manager
director
executive
unspecified
```

Do not infer seniority aggressively.

If insufficient evidence exists, return:

```text
unspecified
```

---

# 18. Workplace taxonomy

Use:

```text
onsite
hybrid
remote
unspecified
```

Do not classify a role as remote unless supported by the job advertisement/source data.

---

# 19. AI enrichment

The LLM's job is **structured extraction and concise synthesis**, not open-ended career advice.

Provide the LLM with:

* company name;
* job title;
* location;
* cleaned job-description text;
* any structured metadata provided by the ATS.

Require schema-constrained output.

Conceptual response schema:

```json
{
  "is_relevant": true,

  "role_family": "machine_learning_engineer",

  "seniority": "mid",

  "job_summary": "2–4 concise sentences",

  "responsibilities": [
    "Responsibility 1",
    "Responsibility 2"
  ],

  "essential_requirements": [
    "Requirement 1",
    "Requirement 2"
  ],

  "preferred_requirements": [
    "Requirement 1"
  ],

  "skills": [
    "Python",
    "PyTorch",
    "AWS"
  ],

  "workplace_type": "hybrid",

  "location": {
    "city": "London",
    "country": "United Kingdom"
  },

  "salary": {
    "stated": false,
    "minimum": null,
    "maximum": null,
    "currency": null,
    "period": null
  }
}
```

Validate all output with Pydantic before persistence.

Invalid output must be retried or marked as failed.

---

# 20. AI extraction rules

The AI system prompt/instructions must explicitly say:

1. Never invent requirements.
2. Never infer a salary where one is not stated.
3. Distinguish essential requirements from desirable/preferred requirements.
4. Do not convert vague wording into stronger requirements.
5. Preserve meaningful years-of-experience requirements.
6. Do not assume technologies not mentioned.
7. Keep responsibilities concise.
8. Remove corporate filler.
9. Do not repeat identical information between sections unnecessarily.
10. If the advertisement is ambiguous, reflect that ambiguity.
11. Use the supplied controlled enum values exactly.
12. Return structured data only.
13. Do not evaluate whether the user personally qualifies for the position.
14. Do not provide a personal relevance score in Phase 1.

---

# 21. Company enrichment

Company enrichment should be cached at company level.

Do not repeatedly ask the LLM:

> What industry is Spotify in?

for every vacancy.

Company fields:

```text
company_summary
industry
sub_industry
```

should be generated once and reused.

Where the careers/job source provides useful company information, use it.

If a company does not yet have enrichment, allow an LLM call based on available company information.

Do not build a web-browsing research agent in Phase 1.

---

# 22. Industry taxonomy

Use a controlled but reasonably broad taxonomy rather than arbitrary strings.

Initial categories may include:

```text
Technology
Artificial Intelligence
Financial Services
Fintech
Insurance
Healthcare
Pharmaceuticals
Biotechnology
Retail
E-commerce
Media
Entertainment
Music
Gaming
Sports
Travel
Transportation
Automotive
Energy
Utilities
Telecommunications
Consulting
Professional Services
Recruitment
Government
Defence
Education
Real Estate
Manufacturing
Gambling
Other
```

Allow:

```text
primary_industry
secondary_industry
```

where useful.

The taxonomy should be stored centrally and designed to evolve.

---

# 23. API design

Create versioned API routes.

For example:

```text
/api/v1/jobs
/api/v1/jobs/{job_id}
/api/v1/companies
/api/v1/companies/{company_id}
/api/v1/filters
/api/v1/system/status
```

---

# 24. GET /api/v1/jobs

Support:

```text
page
page_size

search

company
industry
role_family
seniority
workplace_type
location

date_from

sort
```

Suggested sorts:

```text
newest
oldest
company_asc
company_desc
```

Return pagination metadata.

Example:

```json
{
  "items": [],
  "page": 1,
  "page_size": 20,
  "total": 143,
  "total_pages": 8
}
```

---

# 25. GET /api/v1/jobs/{id}

Return full job detail including:

* company;
* role summary;
* responsibilities;
* essential requirements;
* preferred requirements;
* skills;
* location;
* workplace type;
* salary;
* date posted;
* source;
* application URL.

Do not expose unnecessary internal processing metadata to the UI.

---

# 26. Frontend design philosophy

This is primarily a **phone application delivered through the web**.

Design mobile-first rather than building a desktop dashboard and shrinking it.

Target approximately:

```text
375–430px
```

wide screens first.

Then enhance for tablets and desktops.

Avoid dense traditional data tables on phones.

---

# 27. Mobile navigation

Use simple bottom navigation or equivalent.

Suggested sections:

```text
Jobs
Companies
Settings
```

For Phase 1, Jobs is the primary screen.

Settings can be minimal.

Do not create unnecessary navigation.

---

# 28. Job feed

The default landing page should show the job feed.

Each card should display at minimum:

```text
Company
Job title
Industry
Location
Workplace type
Posted/discovered date
Role family
```

Optionally:

```text
Company logo
```

Example:

```text
Spotify

Machine Learning Engineer

Technology · Music
London · Hybrid

Machine Learning Engineer

Posted 2 days ago
```

Cards should be clean and highly scannable.

Do not display the full description on the feed.

---

# 29. Job detail page

Opening a job should display:

## Header

```text
Company
Job title
Location
Workplace type
Posted date
```

Prominent:

**Apply**

button.

The button must open the original application URL.

---

## Company

Show:

```text
Company summary
Industry
```

Keep this concise.

---

## Role summary

Aim for roughly 2–4 short sentences.

The goal is:

> What is this job actually about?

Avoid generic recruitment language.

---

## Responsibilities

Use bullet points.

Prioritise meaningful responsibilities.

Approximately 3–8 items where sufficient content exists.

---

## Essential requirements

Use bullet points.

---

## Preferred/desirable requirements

Display separately from essential requirements.

Hide the section if none were found.

---

## Skills

Display as compact tags/chips.

Example:

```text
Python
PyTorch
AWS
Docker
LLMs
```

---

## Original listing

Provide:

```text
View original job
```

and/or:

```text
Apply
```

Do not reproduce unnecessary full job-description text by default.

A collapsible **Original description** section may be provided.

---

# 30. Filtering UX

Filters are a core Phase 1 feature.

Support:

* industry;
* company;
* role family;
* seniority;
* workplace type;
* location.

On mobile use:

```text
Filter
```

button opening a drawer/sheet.

Show the number of active filters.

For example:

```text
Filters (3)
```

Allow:

```text
Clear all
```

Filtering should feel immediate.

---

# 31. Search

Provide simple text search across at least:

* job title;
* company;
* job summary;
* skills.

Semantic search is out of scope.

---

# 32. Sorting

Default:

```text
Newest first
```

Allow at minimum:

```text
Newest
Oldest
Company A–Z
```

---

# 33. Empty/loading/error states

Implement polished states for:

* first load;
* no matching jobs;
* API failure;
* enrichment still pending;
* no company summary;
* no stated salary.

Never display raw:

```text
null
undefined
NaN
```

to the user.

---

# 34. Authentication

The app is personal rather than public.

When deployed, it should not expose private dashboard functionality to arbitrary internet users.

Implement lightweight authentication appropriate for a single-user application.

A managed authentication system is preferred.

The architecture should allow multi-user support later, but Phase 1 does not need account management.

Do not spend significant effort building custom authentication infrastructure.

---

# 35. Scheduling

The worker should automatically retrieve vacancies on a configurable interval.

Default target:

```text
every 6 hours
```

The schedule must be configurable via environment/configuration.

It must also be possible to trigger ingestion manually during development/admin operation.

---

# 36. Job lifecycle

During each successful source poll:

```text
Retrieved job
      │
      ├── new → create
      │          ↓
      │        enrich
      │
      └── existing
             ↓
        update last_seen_at
             ↓
       content changed?
          │       │
         no      yes
          │       │
         end    re-enrich
```

Do not immediately mark a job closed because of one failed source request.

A network/API failure must be distinguishable from:

> job no longer present.

---

# 37. Logging

Use structured logging.

At minimum log:

```text
ingestion_started
source_fetch_started
source_fetch_completed
source_fetch_failed

jobs_received
jobs_created
jobs_updated

enrichment_started
enrichment_completed
enrichment_failed

ingestion_completed
```

Include identifiers such as:

```text
company_id
source_id
job_id
```

where appropriate.

Never log:

* API keys;
* auth tokens;
* secrets.

---

# 38. Observability

Provide a basic internal/system status endpoint.

At minimum allow inspection of:

```text
last successful ingestion
number of active jobs
number of jobs pending enrichment
number of failed enrichments
number of configured companies
```

Do not build a full monitoring dashboard in Phase 1.

---

# 39. Retries

Implement bounded retry behaviour for:

* temporary network failures;
* rate limits;
* transient AI API failures.

Use exponential backoff with sensible limits.

Do not retry deterministic validation failures indefinitely.

Store failed states so they can be inspected and retried later.

---

# 40. LLM cost controls

Avoid unnecessary LLM calls.

Implement the following:

### Do not enrich identical content twice

Use:

```text
content_hash
```

If the advertisement has not meaningfully changed, reuse existing enrichment.

### Company caching

Classify/summarise each company once.

### Pre-filter vacancies

Do not send obviously irrelevant roles to the LLM.

### Store model metadata

Record:

```text
provider
model
schema_version
timestamp
```

Do not hard-code cost assumptions.

---

# 41. Security

Follow normal web application security practices.

At minimum:

* credentials stored only in environment variables/secrets;
* no secrets committed to Git;
* server-side validation;
* parameterised database access via ORM;
* authentication on non-public API endpoints;
* safe external URL handling;
* HTML sanitisation where raw HTML is rendered;
* rate limiting where sensible.

Never execute arbitrary HTML/JavaScript from job advertisements.

---

# 42. Privacy

Do not send unnecessary personal information to LLM providers.

Phase 1 does not require the user's CV or personal profile.

Job advertisements are the primary LLM input.

---

# 43. Testing strategy

Tests are mandatory.

Do not consider the project complete merely because the happy path works manually.

## Unit tests

Test:

* Greenhouse normalisation;
* Lever normalisation;
* role-title filtering;
* content hashing;
* enum validation;
* enrichment schema validation;
* job upsert behaviour.

---

## Adapter fixture tests

Store representative sample API responses as test fixtures.

Tests must not depend on live third-party services for every run.

---

## Integration tests

Test:

```text
source payload
→ normalisation
→ persistence
→ enrichment
→ API response
```

Use mocks/fakes for external LLM calls.

---

## Frontend tests

At minimum test:

* job feed rendering;
* job detail rendering;
* filters;
* empty states;
* API error state.

---

## End-to-end test

Implement at least one automated browser test covering:

```text
open app
→ see jobs
→ apply filter
→ open job
→ see summary
→ locate Apply button
```

Do not actually submit an external job application.

Use Playwright or equivalent.

---

# 44. Code quality requirements

The implementation must:

* use typed interfaces;
* avoid duplicated business logic;
* keep source-specific logic inside adapters;
* keep AI-provider-specific logic inside AI service code;
* use database migrations;
* include clear error handling;
* pass formatting/linting;
* pass static type checking;
* include meaningful automated tests;
* avoid large monolithic files;
* avoid unexplained magic constants.

Prefer clarity over abstraction for abstraction's sake.

---

# 45. Documentation

Create:

```text
README.md
docs/architecture.md
docs/data-model.md
docs/job-sources.md
docs/ai-enrichment.md
```

README must include:

1. project purpose;
2. architecture;
3. prerequisites;
4. environment variables;
5. local setup;
6. running frontend;
7. running backend;
8. running worker;
9. database migrations;
10. running tests;
11. adding a company;
12. adding a new source adapter;
13. deployment instructions.

---

# 46. Local development

A new developer should be able to clone the repository and run the system with minimal setup.

Provide:

```text
docker-compose.yml
.env.example
```

Docker Compose should provide at least the required local database.

Containerising every development process is optional if it harms developer experience.

The README must provide exact commands.

---

# 47. Seed data

Provide seed functionality for companies and sources.

Use a configuration file such as:

```yaml
companies:

  - name: Example One
    website: https://example.com
    sources:
      - type: greenhouse
        identifier: exampleone

  - name: Example Two
    website: https://example.org
    sources:
      - type: lever
        identifier: exampletwo
```

Real companies can replace examples when supplied.

Running the seed process repeatedly must be idempotent.

---

# 48. Deployment architecture

The target production architecture should conceptually be:

```text
                    Internet
                        │
                        ▼
                ┌──────────────┐
                │   Next.js    │
                │   Web App    │
                └──────┬───────┘
                       │ HTTPS
                       ▼
                ┌──────────────┐
                │   FastAPI    │
                │     API      │
                └──────┬───────┘
                       │
                       ▼
                 ┌───────────┐
                 │PostgreSQL │
                 └─────▲─────┘
                       │
                       │
                ┌──────┴───────┐
                │ Python Worker│
                │              │
                │ ingest       │
                │ enrich       │
                │ schedule     │
                └──────────────┘
```

The frontend and API should communicate over HTTPS.

The worker should never require direct access from the public internet.

---

# 49. Mobile/PWA readiness

The application must:

* include responsive metadata;
* use responsive layouts;
* support touch interactions;
* avoid hover-only controls;
* use touch-friendly target sizes;
* avoid horizontal page scrolling at common mobile widths;
* include suitable application icons;
* support mobile home-screen use;
* use sensible browser theme metadata.

Test on both:

```text
iPhone-sized viewport
desktop viewport
```

The mobile experience takes priority where compromises are required.

---

# 50. Performance expectations

The job feed must not wait for AI processing during a user request.

All expensive enrichment occurs asynchronously beforehand.

The read path should primarily be:

```text
browser
→ API
→ PostgreSQL
```

not:

```text
browser
→ LLM
→ scraper
→ external website
```

Aim for responsive feed and filter interactions.

Use pagination rather than returning the entire historical dataset.

---

# 51. Data ownership principle

Always retain:

```text
raw source information
```

separately from:

```text
derived AI information
```

Conceptually:

```text
RAW TRUTH
Job advertisement from employer
          │
          ▼
DERIVED DATA
AI summary / classification
```

Never overwrite the original advertisement with an AI summary.

This allows the enrichment system to be rerun when:

* prompts improve;
* schemas change;
* better models become available.

---

# 52. Version AI enrichment

Define:

```text
AI_SCHEMA_VERSION
```

For example:

```text
1
```

Store it against each enrichment.

If the schema later becomes version 2, old jobs can be identified and reprocessed.

Similarly version the enrichment instructions/prompt where practical.

---

# 53. Database constraints/indexes

Create appropriate indexes for common queries including:

```text
date_posted
date_discovered
company_id
role_family
seniority
status
workplace_type
```

Use unique constraints for source identity.

Avoid premature database optimisation, but ensure filtering does not require full scans for ordinary fields as the dataset grows.

---

# 54. Accessibility

Follow sensible accessibility practices:

* semantic HTML;
* labelled controls;
* keyboard navigation;
* sufficient contrast;
* focus states;
* accessible dialogs/drawers;
* meaningful button labels.

The Apply button must be unmistakable.

---

# 55. UI visual direction

The application should feel more like a polished consumer product than an enterprise analytics dashboard.

Aim for:

* minimal interface;
* generous spacing;
* strong typography;
* simple hierarchy;
* subtle borders;
* restrained colour;
* compact information chips;
* high scannability.

Avoid:

* dense spreadsheets;
* tiny controls;
* excessive charts;
* large blocks of prose;
* generic admin-dashboard styling;
* unnecessary gradients/animations.

The product is fundamentally a **decision feed**.

---

# 56. Suggested initial screens

Build the following.

## `/jobs`

Primary job feed.

Includes:

```text
Search
Filters
Sort
Job cards
Pagination/infinite loading
```

---

## `/jobs/[id]`

Detailed job view.

---

## `/companies`

Simple company list showing:

```text
Company
Industry
Number of active vacancies
```

---

## `/companies/[id]`

Show:

```text
Company name
Company summary
Industry
Active relevant vacancies
```

---

## `/settings`

Minimal Phase 1 settings/status screen.

May show:

```text
Last job refresh
Configured companies
System status
```

Do not implement the Phase 2 personal preference system yet.

---

# 57. Administration

Do not build a large admin UI.

Administrative operations can initially be handled through:

* configuration;
* seed files;
* CLI commands;
* secure internal endpoints where useful.

Provide developer commands for:

```text
run ingestion now
run enrichment now
retry failed enrichment
seed companies
```

---

# 58. Manual refresh

Provide an authenticated way to trigger a refresh manually.

This can initially be exposed through the Settings page.

Example:

```text
Last refreshed:
17 Aug 2026, 14:32

[Refresh jobs]
```

The UI request should trigger background processing rather than hold an HTTP request open while every source and LLM call completes.

Show:

```text
Refresh started
```

and allow the UI to retrieve updated status.

---

# 59. Dates and timezone

Store timestamps in UTC.

Render dates appropriately for the user's configured/local timezone.

Relative descriptions such as:

```text
Today
Yesterday
2 days ago
```

are useful in the feed.

Preserve the original posted timestamp when supplied by the source.

Maintain a separate:

```text
date_discovered
```

because the source may not provide publication date.

---

# 60. Salary handling

Only populate numeric salary values when they can be confidently extracted from stated job information.

Support:

```text
minimum
maximum
currency
period
raw_text
```

Example periods:

```text
hour
day
month
year
```

Never estimate salary.

If the advert says:

```text
Competitive
```

store that only in `salary_raw`.

---

# 61. Location handling

Preserve:

```text
location_raw
```

and create normalised fields separately.

For example:

```text
location_raw:
"London, England, United Kingdom / Hybrid"

city:
London

country:
United Kingdom

workplace_type:
hybrid
```

Never destroy source information through normalisation.

---

# 62. Application URLs

Where possible, use the employer/ATS's direct application or vacancy URL.

Do not generate redirect URLs unnecessarily.

Validate that stored URLs use:

```text
http
https
```

schemes.

The application must never create fake application URLs.

---

# 63. Phase 1 acceptance criteria

Phase 1 is considered functionally complete when all the following are true.

## Ingestion

* [ ] Greenhouse adapter successfully retrieves published jobs from configured companies.
* [ ] Lever adapter successfully retrieves published jobs from configured companies.
* [ ] Adding another company using an existing supported ATS does not require scraper code changes.
* [ ] Duplicate ingestion runs do not create duplicate vacancies.
* [ ] Updated adverts can be detected.
* [ ] Raw job descriptions are preserved.

## Filtering

* [ ] Obviously irrelevant company vacancies are filtered before expensive AI processing.
* [ ] Relevant AI/ML/Data roles are retained with reasonable recall.

## AI

* [ ] Relevant jobs are enriched automatically.
* [ ] AI responses are validated against a strict schema.
* [ ] Responsibilities are separated from requirements.
* [ ] Essential and preferred requirements are separated.
* [ ] Role family uses controlled values.
* [ ] Seniority uses controlled values.
* [ ] Industry classification is available.
* [ ] Failed enrichment does not delete or hide the raw vacancy permanently.
* [ ] Unchanged jobs are not repeatedly re-enriched.

## Dashboard

* [ ] User can see all active relevant jobs.
* [ ] User can search jobs.
* [ ] User can filter by company.
* [ ] User can filter by industry.
* [ ] User can filter by role family.
* [ ] User can filter by seniority.
* [ ] User can filter by workplace type.
* [ ] User can open a vacancy.
* [ ] User can see a concise job summary.
* [ ] User can see responsibilities.
* [ ] User can see essential requirements.
* [ ] User can see preferred requirements where present.
* [ ] User can see skills.
* [ ] User can see company summary.
* [ ] User can follow the original application link.

## Mobile

* [ ] Application works cleanly at an approximately 390px-wide viewport.
* [ ] No unintended horizontal scrolling exists.
* [ ] Filters are easy to operate by touch.
* [ ] Job cards are readable without zooming.
* [ ] Job-detail content is highly scannable.
* [ ] Apply button is immediately accessible.

## Engineering

* [ ] Database migrations exist.
* [ ] Unit tests pass.
* [ ] Integration tests pass.
* [ ] End-to-end test passes.
* [ ] Linting passes.
* [ ] Type checking passes.
* [ ] README setup instructions work from a clean checkout.
* [ ] `.env.example` documents every required environment variable.
* [ ] No credentials are committed to source control.

## Deployment

* [ ] Production database can be provisioned.
* [ ] Web frontend can be deployed.
* [ ] API can be deployed.
* [ ] Worker can run independently.
* [ ] Scheduled ingestion runs successfully.
* [ ] Application is protected by authentication.
* [ ] Application is usable from a mobile browser over HTTPS.

---

# 64. Phase 1 demonstration scenario

Before declaring Phase 1 complete, demonstrate the following workflow using real configured companies.

### Step 1

Start with an empty database.

### Step 2

Seed at least several real companies spanning both:

```text
Greenhouse
Lever
```

### Step 3

Run ingestion.

Show that vacancies have been retrieved.

### Step 4

Show that obvious non-AI/ML/Data roles have been rejected by the prefilter.

### Step 5

Run enrichment.

Show structured output for several different job types.

### Step 6

Open the mobile web interface.

### Step 7

Search for:

```text
Machine Learning
```

### Step 8

Filter:

```text
Role family:
Machine Learning Engineer
```

### Step 9

Open a result.

Demonstrate:

```text
company summary
role summary
responsibilities
essential requirements
preferred requirements
skills
location
workplace type
```

### Step 10

Click:

```text
Apply
```

and verify that the correct employer/ATS vacancy is opened.

---

# 65. Required implementation order

Build the application in this order.

## Milestone 1 — Foundation

Implement:

```text
repository
PostgreSQL
migrations
FastAPI
Next.js
local environment
```

Verify end-to-end frontend → API → database connectivity.

---

## Milestone 2 — Domain model

Implement:

```text
Company
CompanySource
Job
```

plus seed infrastructure.

---

## Milestone 3 — Greenhouse

Implement and test:

```text
GreenhouseAdapter
```

Retrieve and persist real jobs.

Do not implement AI yet.

---

## Milestone 4 — Lever

Implement and test:

```text
LeverAdapter
```

Both systems should produce the same canonical Job model.

---

## Milestone 5 — Filtering

Implement the title-based candidate-role filter.

Verify non-relevant jobs are discarded appropriately.

---

## Milestone 6 — AI enrichment

Implement:

```text
AIEnrichmentService
Pydantic schema
prompt/instructions
validation
retry behaviour
persistence
```

---

## Milestone 7 — Company enrichment

Implement cached:

```text
industry
sub-industry
company summary
```

---

## Milestone 8 — Jobs API

Implement pagination, search, sorting and filtering.

---

## Milestone 9 — Mobile frontend

Implement:

```text
jobs feed
filters
search
job details
companies
```

Focus heavily on phone UX.

---

## Milestone 10 — Worker/scheduler

Automate:

```text
ingestion
enrichment
refresh lifecycle
```

---

## Milestone 11 — Authentication and deployment

Deploy the complete system.

---

## Milestone 12 — Hardening

Complete:

```text
tests
logging
error handling
documentation
performance review
mobile testing
```

---

# 66. Important architectural rule

**Do not couple collection, enrichment and presentation.**

These are separate stages:

```text
COLLECT
"What did the employer publish?"

        ↓

ENRICH
"What structured information can we extract?"

        ↓

PRESENT
"What does the user need to see?"
```

The dashboard should still be able to display a newly collected vacancy even if enrichment is pending or temporarily fails.

---

# 67. Important AI rule

Treat LLM output as **derived untrusted data**.

Therefore:

```text
LLM response
     ↓
schema validation
     ↓
business validation
     ↓
database
```

Never:

```text
LLM response
     ↓
assume valid
     ↓
database/UI
```

---

# 68. Important product rule

Optimise the application for:

> **rapid rejection of unsuitable vacancies**

rather than maximising how much information appears on screen.

The dashboard is not intended to reproduce the original vacancy.

The employer already provides that.

The application's value comes from converting a long vacancy into:

```text
What is it?

What would I do?

What do they require?

What company/industry is this?

Where is it?

How do I apply?
```

That should guide every UX decision.

---

# 69. Future extension points

Architect—but do not implement—support for future fields such as:

```text
user_interest_status

user_company_preference
user_industry_preference

personal_relevance_score

candidate_skill_match
candidate_experience_match

embedding

application_status

user_feedback
```

Avoid schema choices that make these difficult to add later.

---

# 70. Definition of done

Phase 1 is done when this statement is true:

> I can open the application on my phone, see newly collected AI/ML/Data vacancies from dozens of companies, filter them, open a vacancy, understand the company and role in seconds from concise structured information, and press one button to reach the real application page.

Do not begin implementing personalised ranking, CV matching or recommendation learning until this workflow is reliable.
