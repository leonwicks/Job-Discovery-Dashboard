# Data model

`Company` owns stable industry and summary metadata. `CompanySource` identifies an enabled Greenhouse or Lever board. `Job` preserves raw description separately from cleaned text and derived structured enrichment. A unique `(source_type, source_job_id)` constraint makes repeated collection idempotent; `content_hash` detects material changes and marks enrichment pending. JSONB fields retain responsibilities, requirements, and skills. Timestamps are stored in UTC.
