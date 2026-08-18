"""The only boundary where provider-specific AI code belongs."""
import re
from datetime import datetime, timezone
from typing import Optional, Protocol
from .models import Job, RoleFamily, Seniority, WorkplaceType, EnrichmentStatus, JobStatus
from .schemas import JobEnrichment, LocationExtraction
class AIEnrichmentService(Protocol):
    async def enrich_job(self, job:Job)->JobEnrichment: ...
class LocalExtractionService:
    """Safe offline fallback used without credentials; it never fabricates ad facts."""
    async def enrich_job(self,job:Job)->JobEnrichment:
        title=job.title.lower(); text=job.clean_description.lower()
        role=RoleFamily.machine_learning_engineer if "machine learning" in title or "ml engineer" in title else RoleFamily.data_scientist if "data scientist" in title else RoleFamily.ai_engineer if "ai" in title else RoleFamily.other_relevant
        seniority=next((value for term,value in [("principal",Seniority.principal),("staff",Seniority.staff),("senior",Seniority.senior),("lead",Seniority.lead),("junior",Seniority.junior)] if term in title),Seniority.unspecified)
        workplace=WorkplaceType.remote if "remote" in (job.location_raw or "").lower() else WorkplaceType.hybrid if "hybrid" in (job.location_raw or "").lower() else WorkplaceType.unspecified
        skills=[s for s in ["Python","PyTorch","TensorFlow","SQL","AWS","GCP","Azure"] if s.lower() in text]
        return JobEnrichment(is_relevant=True,role_family=role,seniority=seniority,workplace_type=workplace,location=LocationExtraction(city=job.city,country=job.country),job_summary=f"{job.title} at {job.company.name}. Review the original listing for the employer's full responsibilities and requirements.",skills=skills)
async def enrich_pending(db, service:Optional[AIEnrichmentService]=None)->int:
    service=service or LocalExtractionService(); jobs=db.query(Job).filter(Job.ai_enrichment_status==EnrichmentStatus.pending).limit(100).all(); done=0
    for job in jobs:
        job.ai_enrichment_status=EnrichmentStatus.processing; job.enrichment_attempt_count+=1; db.commit()
        try:
            data=await service.enrich_job(job)
            if not data.is_relevant: job.role_family=RoleFamily.not_relevant; job.status=JobStatus.closed
            else:
                job.role_family=data.role_family; job.seniority=data.seniority; job.workplace_type=data.workplace_type; job.city=data.location.city; job.country=data.location.country; job.job_summary=data.job_summary; job.responsibilities=data.responsibilities; job.essential_requirements=data.essential_requirements; job.preferred_requirements=data.preferred_requirements; job.skills=data.skills; job.salary_min=data.salary.minimum; job.salary_max=data.salary.maximum; job.salary_currency=data.salary.currency; job.salary_period=data.salary.period
            job.ai_enrichment_status=EnrichmentStatus.completed; job.ai_enriched_at=datetime.now(timezone.utc); job.ai_schema_version=1; job.last_enrichment_error=None; done+=1
        except Exception as exc: job.ai_enrichment_status=EnrichmentStatus.failed; job.last_enrichment_error=str(exc)
        db.commit()
    return done
