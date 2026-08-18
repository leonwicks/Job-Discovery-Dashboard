# AI enrichment

The intended enrichment boundary is a single `AIEnrichmentService` implementation that returns the Pydantic `JobEnrichment` schema. The schema constrains role family, seniority, workplace type and location/salary shape. Prompts must require extraction only: never invent requirements, salary, technologies or user-specific suitability. Persist only validated output, record attempts/errors, and retain raw ads unchanged. `ai_schema_version` allows safe reprocessing after schema changes.
