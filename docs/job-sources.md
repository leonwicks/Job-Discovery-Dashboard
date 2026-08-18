# Job sources

Greenhouse uses `https://boards-api.greenhouse.io/v1/boards/{identifier}/jobs?content=true`. Lever uses `https://api.lever.co/v0/postings/{identifier}?mode=json`. Company configuration lives in `infrastructure/seed-companies.yaml`; adapters do not contain employer-specific code. Fixture-based adapter tests should be expanded whenever ATS payload shapes change.
