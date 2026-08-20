"""Source-grounded AI enrichment for jobs and companies."""
import re
from datetime import datetime, timezone
from typing import Optional, Protocol

from sqlalchemy import select

from .config import settings
from .models import Company, EnrichmentStatus, Job, JobStatus, RoleFamily, Seniority, WorkplaceType
from .schemas import CompanyEnrichment, JobEnrichment, LocationExtraction


class AIEnrichmentService(Protocol):
    async def enrich_job(self, job: Job) -> JobEnrichment: ...
    async def enrich_company(self, company: Company, evidence: str) -> CompanyEnrichment: ...


def _normalise(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip().casefold()


def _requirements_are_source_faithful(job: Job, data: JobEnrichment) -> bool:
    source = _normalise(job.clean_description)
    return all(_normalise(item) in source for item in [*data.essential_requirements, *data.preferred_requirements])


class LocalExtractionService:
    """Safe fallback when no API key is configured; it never fabricates listing facts."""

    async def enrich_job(self, job: Job) -> JobEnrichment:
        title, text = job.title.lower(), job.clean_description.lower()
        role = RoleFamily.machine_learning_engineer if "machine learning" in title or "ml engineer" in title else RoleFamily.data_scientist if "data scientist" in title else RoleFamily.ai_engineer if "ai" in title else RoleFamily.other_relevant
        seniority = next((value for term, value in [("principal", Seniority.principal), ("staff", Seniority.staff), ("senior", Seniority.senior), ("lead", Seniority.lead), ("junior", Seniority.junior)] if term in title), Seniority.unspecified)
        workplace = WorkplaceType.remote if "remote" in (job.location_raw or "").lower() else WorkplaceType.hybrid if "hybrid" in (job.location_raw or "").lower() else WorkplaceType.unspecified
        skills = [skill for skill in ["Python", "PyTorch", "TensorFlow", "SQL", "AWS", "GCP", "Azure"] if skill.lower() in text]
        return JobEnrichment(is_relevant=True, role_family=role, seniority=seniority, workplace_type=workplace, location=LocationExtraction(city=job.city, country=job.country), job_summary=f"{job.title} at {job.company.name}.", role_overview=[f"Focuses on the responsibilities described in the {job.title} listing."], skills=skills)

    async def enrich_company(self, company: Company, evidence: str) -> CompanyEnrichment:
        industry = company.primary_industry or "its stated field"
        return CompanyEnrichment(company_summary=f"{company.name} is listed in the dashboard as operating in {industry}. The available vacancies provide the source context for its work and hiring needs.")


class OpenAIEnrichmentService:
    def __init__(self) -> None:
        from openai import AsyncOpenAI
        self.client = AsyncOpenAI(api_key=settings().openai_api_key)
        self.model = settings().openai_model

    async def enrich_job(self, job: Job) -> JobEnrichment:
        response = await self.client.responses.parse(
            model=self.model,
            input=[
                {"role": "system", "content": "You extract factual job-listing data. Never invent or infer facts not in the listing. Requirements must be copied verbatim from the source text, preserving their source order, with only whitespace and HTML cleanup allowed. role_overview must be 1 to 5 concise bullets covering the role's most important responsibilities and impact, not every task."},
                {"role": "user", "content": f"Company: {job.company.name}\nTitle: {job.title}\nLocation: {job.location_raw or 'Not stated'}\n\nJob listing:\n{job.clean_description}"},
            ],
            text_format=JobEnrichment,
        )
        if not response.output_parsed:
            raise ValueError("OpenAI returned no parsed job enrichment")
        value = response.output_parsed
        if not _requirements_are_source_faithful(job, value):
            raise ValueError("Model returned requirements not present in the source listing")
        return value

    async def enrich_company(self, company: Company, evidence: str) -> CompanyEnrichment:
        response = await self.client.responses.parse(
            model=self.model,
            input=[
                {"role": "system", "content": "Write a factual company overview using only the supplied evidence. Return exactly two or three concise sentences. Never invent products, customers, scale, funding, culture, or technologies."},
                {"role": "user", "content": f"Company: {company.name}\nIndustry: {company.primary_industry or 'Not stated'}\nExisting summary: {company.company_summary or 'None'}\n\nEvidence from active job listings:\n{evidence}"},
            ],
            text_format=CompanyEnrichment,
        )
        if not response.output_parsed:
            raise ValueError("OpenAI returned no parsed company enrichment")
        return response.output_parsed


def enrichment_service() -> AIEnrichmentService:
    return OpenAIEnrichmentService() if settings().openai_api_key else LocalExtractionService()


async def enrich_pending(db, service: Optional[AIEnrichmentService] = None, force: bool = False) -> int:
    service = service or enrichment_service()
    query = db.query(Job).filter(Job.status == JobStatus.active)
    query = query.filter(Job.ai_enrichment_status == EnrichmentStatus.pending) if not force else query
    jobs = query.order_by(Job.date_discovered.desc()).limit(100 if not force else 1000).all()
    done = 0
    for job in jobs:
        job.ai_enrichment_status = EnrichmentStatus.processing; job.enrichment_attempt_count += 1; db.commit()
        try:
            data = await service.enrich_job(job)
            if not data.is_relevant:
                job.role_family = RoleFamily.not_relevant; job.status = JobStatus.closed
            else:
                job.role_family = data.role_family; job.seniority = data.seniority; job.workplace_type = data.workplace_type; job.city = data.location.city; job.country = data.location.country
                job.job_summary = data.job_summary; job.role_overview = data.role_overview; job.responsibilities = data.responsibilities; job.essential_requirements = data.essential_requirements; job.preferred_requirements = data.preferred_requirements; job.skills = data.skills
                job.salary_min = data.salary.minimum; job.salary_max = data.salary.maximum; job.salary_currency = data.salary.currency; job.salary_period = data.salary.period
            job.ai_enrichment_status = EnrichmentStatus.completed; job.ai_enriched_at = datetime.now(timezone.utc); job.ai_schema_version = settings().ai_schema_version; job.last_enrichment_error = None; done += 1
        except Exception as exc:
            job.ai_enrichment_status = EnrichmentStatus.failed; job.last_enrichment_error = str(exc)
        db.commit()
    return done


async def enrich_companies_pending(db, service: Optional[AIEnrichmentService] = None, force: bool = False) -> int:
    service = service or enrichment_service()
    query = db.query(Company)
    query = query.filter(Company.summary_enrichment_status == EnrichmentStatus.pending) if not force else query
    companies = query.order_by(Company.name).all()
    done = 0
    for company in companies:
        company.summary_enrichment_status = EnrichmentStatus.processing; company.summary_enrichment_attempt_count += 1; db.commit()
        try:
            listings = db.scalars(select(Job.clean_description).where(Job.company_id == company.id, Job.status == JobStatus.active).order_by(Job.date_discovered.desc()).limit(3)).all()
            evidence = "\n\n".join(listings)
            if not evidence:
                raise ValueError("No active listing evidence is available for this company")
            data = await service.enrich_company(company, evidence)
            company.company_summary = data.company_summary; company.summary_enrichment_status = EnrichmentStatus.completed; company.summary_enriched_at = datetime.now(timezone.utc); company.summary_ai_schema_version = settings().ai_schema_version; company.summary_last_enrichment_error = None; done += 1
        except Exception as exc:
            company.summary_enrichment_status = EnrichmentStatus.failed; company.summary_last_enrichment_error = str(exc)
        db.commit()
    return done
