import hashlib, json, re, ssl
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Optional, Protocol
import httpx
import truststore
from bs4 import BeautifulSoup
from sqlalchemy import select
from sqlalchemy.orm import Session
from .models import CompanySource, Job, SourceType, EnrichmentStatus, JobStatus
from .relevance import is_candidate_title, normalise_title
SYSTEM_SSL_CONTEXT=truststore.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
@dataclass
class SourceJob: source_job_id:str; title:str; location:Optional[str]; description_html:str; source_url:str; application_url:Optional[str]; posted_at:Optional[datetime]=None
class JobSourceAdapter(Protocol):
    async def fetch_jobs(self, source:CompanySource)->list[SourceJob]: ...
def clean_html(html:str)->str: return re.sub(r"\s+"," ",BeautifulSoup(html,"html.parser").get_text(" ",strip=True)).strip()
def content_hash(company:str, job:SourceJob)->str: return hashlib.sha256(f"{company}|{job.title}|{job.location}|{clean_html(job.description_html)}".encode()).hexdigest()
class GreenhouseAdapter:
    async def fetch_jobs(self,source):
        url=f"https://boards-api.greenhouse.io/v1/boards/{source.source_identifier}/jobs?content=true"
        async with httpx.AsyncClient(timeout=30,verify=SYSTEM_SSL_CONTEXT) as client: payload=(await client.get(url)).raise_for_status().json()
        return [SourceJob(str(j["id"]),j["title"],j.get("location",{}).get("name"),j.get("content",""),j.get("absolute_url",url),j.get("absolute_url"),datetime.fromisoformat(j["updated_at"].replace("Z","+00:00")) if j.get("updated_at") else None) for j in payload.get("jobs",[])]
class LeverAdapter:
    async def fetch_jobs(self,source):
        url=f"https://api.lever.co/v0/postings/{source.source_identifier}?mode=json"
        async with httpx.AsyncClient(timeout=30,verify=SYSTEM_SSL_CONTEXT) as client: payload=(await client.get(url)).raise_for_status().json()
        return [SourceJob(j["id"],j["text"],j.get("categories",{}).get("location"),j.get("descriptionPlain") or j.get("description",""),j.get("hostedUrl",url),j.get("applyUrl") or j.get("hostedUrl"),datetime.fromtimestamp(j["createdAt"]/1000,tz=timezone.utc) if j.get("createdAt") else None) for j in payload]
def ashby_page_data(html:str)->dict:
    match=re.search(r"window\.__appData\s*=\s*",html)
    if not match: raise ValueError("Ashby job-board data was not found")
    return json.JSONDecoder().raw_decode(html[match.end():])[0]
class AshbyAdapter:
    async def fetch_jobs(self,source):
        board_url=f"https://jobs.ashbyhq.com/{source.source_identifier}"
        async with httpx.AsyncClient(timeout=30, follow_redirects=True,verify=SYSTEM_SSL_CONTEXT) as client:
            board=ashby_page_data((await client.get(board_url)).raise_for_status().text)
            postings=board.get("jobBoard",{}).get("jobPostings",[])
            candidates=[p for p in postings if is_candidate_title(p["title"])]
            result=[]
            for posting in candidates:
                url=f"{board_url}/{posting['id']}"
                detail=ashby_page_data((await client.get(url)).raise_for_status().text).get("posting") or {}
                result.append(SourceJob(posting["id"],posting["title"],posting.get("locationName"),detail.get("descriptionHtml", ""),url,url))
        return result
class WorkableAdapter:
    async def fetch_jobs(self,source):
        board_url=f"https://apply.workable.com/{source.source_identifier}/jobs.md"
        async with httpx.AsyncClient(timeout=30, follow_redirects=True,verify=SYSTEM_SSL_CONTEXT) as client: markdown=(await client.get(board_url)).raise_for_status().text
        rows=re.findall(r"^\| (.*?) \| .*? \| (.*?) \| .*? \| .*? \| (\d{4}-\d\d-\d\d) \| \[View\]\((.*?)\) \|$",markdown,re.MULTILINE)
        result=[]
        for title,location,posted,url in rows:
            if not is_candidate_title(title): continue
            async with httpx.AsyncClient(timeout=30, follow_redirects=True,verify=SYSTEM_SSL_CONTEXT) as client: description=(await client.get(url)).raise_for_status().text
            result.append(SourceJob(url.rsplit("/",1)[-1].removesuffix(".md"),title,location,description,url,url,datetime.fromisoformat(posted).replace(tzinfo=timezone.utc)))
        return result
ADAPTERS={SourceType.greenhouse:GreenhouseAdapter(),SourceType.lever:LeverAdapter(),SourceType.ashby:AshbyAdapter(),SourceType.workable:WorkableAdapter()}
def upsert_job(db:Session, source:CompanySource, item:SourceJob)->Optional[Job]:
    if not is_candidate_title(item.title): return None
    digest=content_hash(source.company.name,item); existing=db.scalar(select(Job).where(Job.source_type==source.source_type,Job.source_job_id==item.source_job_id)); now=datetime.now(timezone.utc); cleaned=clean_html(item.description_html)
    if existing:
        changed=existing.content_hash!=digest; existing.last_seen_at=now; existing.source_url=item.source_url; existing.application_url=item.application_url
        if changed: existing.title=item.title; existing.title_normalised=normalise_title(item.title); existing.location_raw=item.location; existing.raw_description=item.description_html; existing.clean_description=cleaned; existing.content_hash=digest; existing.ai_enrichment_status=EnrichmentStatus.pending; source.company.summary_enrichment_status=EnrichmentStatus.pending
        return existing
    job=Job(company_id=source.company_id,source_type=source.source_type,source_job_id=item.source_job_id,source_url=item.source_url,application_url=item.application_url,title=item.title,title_normalised=normalise_title(item.title),location_raw=item.location,location_normalised=item.location,raw_description=item.description_html,clean_description=cleaned,date_posted=item.posted_at,status=JobStatus.active,content_hash=digest)
    source.company.summary_enrichment_status=EnrichmentStatus.pending; db.add(job); return job
async def ingest_sources(db:Session)->int:
    sources=db.scalars(select(CompanySource).where(CompanySource.enabled==True)).all(); count=0
    for source in sources:
        try:
            for item in await ADAPTERS[source.source_type].fetch_jobs(source):
                if upsert_job(db,source,item): count+=1
            source.last_checked_at=source.last_successful_check_at=datetime.now(timezone.utc); source.last_error=None; db.commit()
        except Exception as e: source.last_error=str(e); source.last_checked_at=datetime.now(timezone.utc); db.commit()
    return count
