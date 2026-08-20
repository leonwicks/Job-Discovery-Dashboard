import math
from typing import Optional
from fastapi import BackgroundTasks, Depends, FastAPI, HTTPException, Header, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, joinedload
from .config import settings
from .database import SessionLocal, get_db
from .ingestion import ingest_sources
from .enrichment import enrich_companies_pending, enrich_pending
from .models import Company, Job, JobStatus, RoleFamily, Seniority, WorkplaceType
from .schemas import CompanyCard, CompanyOut, JobCard, JobDetail, JobsPage
app=FastAPI(title="Job Discovery API",version="1.0.0")
app.add_middleware(CORSMiddleware,allow_origins=settings().allowed_origins,allow_credentials=True,allow_methods=["*"],allow_headers=["*"])
def card(job:Job)->JobCard: return JobCard(id=job.id,title=job.title,location_raw=job.location_raw,city=job.city,workplace_type=job.workplace_type,role_family=job.role_family,seniority=job.seniority,job_summary=job.job_summary,date_posted=job.date_posted,date_discovered=job.date_discovered,company=CompanyOut.model_validate(job.company))
def filtered_jobs(search:Optional[str]=None,company:Optional[int]=None,industry:Optional[str]=None,role_family:Optional[RoleFamily]=None,seniority:Optional[Seniority]=None,workplace_type:Optional[WorkplaceType]=None,location:Optional[str]=None):
    q=select(Job).join(Job.company).where(Job.status==JobStatus.active)
    if search: q=q.where(or_(Job.title.ilike(f"%{search}%"),Job.job_summary.ilike(f"%{search}%"),Company.name.ilike(f"%{search}%")))
    if company: q=q.where(Job.company_id==company)
    if industry: q=q.where(Company.primary_industry==industry)
    if role_family: q=q.where(Job.role_family==role_family)
    if seniority: q=q.where(Job.seniority==seniority)
    if workplace_type: q=q.where(Job.workplace_type==workplace_type)
    if location and location != "all": q=q.where(or_(Job.location_raw.ilike(f"%{location}%"),Job.city.ilike(f"%{location}%")))
    return q
@app.get("/health")
def health(): return {"status":"ok"}
@app.get("/api/v1/jobs",response_model=JobsPage)
def jobs(page:int=Query(1,ge=1),page_size:int=Query(20,ge=1,le=100),search:Optional[str]=None,company:Optional[int]=None,industry:Optional[str]=None,role_family:Optional[RoleFamily]=None,seniority:Optional[Seniority]=None,workplace_type:Optional[WorkplaceType]=None,location:Optional[str]=None,sort:str="newest",db:Session=Depends(get_db)):
    q=filtered_jobs(search,company,industry,role_family,seniority,workplace_type,location)
    total=db.scalar(select(func.count()).select_from(q.subquery())) or 0
    ordering={"oldest":Job.date_discovered.asc(),"company_asc":Company.name.asc(),"company_desc":Company.name.desc()}.get(sort,Job.date_discovered.desc())
    rows=db.scalars(q.options(joinedload(Job.company)).order_by(ordering).offset((page-1)*page_size).limit(page_size)).unique().all()
    return JobsPage(items=[card(j) for j in rows],page=page,page_size=page_size,total=total,total_pages=math.ceil(total/page_size) if total else 0)
@app.get("/api/v1/jobs/{job_id}",response_model=JobDetail)
def job(job_id:int,db:Session=Depends(get_db)):
    value=db.scalar(select(Job).options(joinedload(Job.company)).where(Job.id==job_id))
    if not value: raise HTTPException(404,"Job not found")
    return JobDetail(**card(value).model_dump(),application_url=value.application_url,source_url=value.source_url,salary_raw=value.salary_raw,salary_min=float(value.salary_min) if value.salary_min else None,salary_max=float(value.salary_max) if value.salary_max else None,salary_currency=value.salary_currency,salary_period=value.salary_period,role_overview=value.role_overview or [],responsibilities=value.responsibilities or [],essential_requirements=value.essential_requirements or [],preferred_requirements=value.preferred_requirements or [],skills=value.skills or [])
@app.get("/api/v1/companies",response_model=list[CompanyCard])
def companies(search:Optional[str]=None,industry:Optional[str]=None,role_family:Optional[RoleFamily]=None,seniority:Optional[Seniority]=None,workplace_type:Optional[WorkplaceType]=None,location:Optional[str]=None,db:Session=Depends(get_db)):
    q=filtered_jobs(search=search,industry=industry,role_family=role_family,seniority=seniority,workplace_type=workplace_type,location=location)
    filtered=q.subquery()
    rows=db.execute(select(Company,func.count(filtered.c.id).label("active_job_count")).select_from(filtered).join(Company,filtered.c.company_id==Company.id).group_by(Company.id).order_by(Company.name)).all()
    return [CompanyCard(**CompanyOut.model_validate(company).model_dump(),active_job_count=count) for company,count in rows]
@app.get("/api/v1/companies/{company_id}",response_model=CompanyOut)
def company(company_id:int,db:Session=Depends(get_db)):
    c=db.get(Company,company_id)
    if not c: raise HTTPException(404,"Company not found")
    return CompanyOut.model_validate(c)
@app.get("/api/v1/filters")
def filters(db:Session=Depends(get_db)):
    return {"companies":[{"id":c.id,"name":c.name} for c in db.scalars(select(Company).order_by(Company.name))],"industries":[x for x in db.scalars(select(Company.primary_industry).where(Company.primary_industry.is_not(None)).distinct())],"role_families":[x.value for x in RoleFamily if x!=RoleFamily.not_relevant],"seniorities":[x.value for x in Seniority],"workplace_types":[x.value for x in WorkplaceType]}
@app.get("/api/v1/system/status")
def status(db:Session=Depends(get_db)): return {"configured_companies":db.scalar(select(func.count()).select_from(Company)) or 0,"active_jobs":db.scalar(select(func.count()).select_from(Job).where(Job.status==JobStatus.active)) or 0}
async def run_refresh():
    db=SessionLocal()
    try:
        await ingest_sources(db)
        await enrich_pending(db)
        await enrich_companies_pending(db)
    finally: db.close()
async def run_reenrichment():
    db=SessionLocal()
    try:
        await enrich_pending(db, force=True)
        await enrich_companies_pending(db, force=True)
    finally: db.close()
@app.post("/api/v1/system/refresh",status_code=202)
async def refresh(background_tasks:BackgroundTasks,x_admin_key:str=Header(default="")):
    if x_admin_key!=settings().admin_api_key: raise HTTPException(401,"Unauthorised")
    background_tasks.add_task(run_refresh); return {"message":"Refresh started"}
@app.post("/api/v1/system/re-enrich",status_code=202)
async def re_enrich(background_tasks:BackgroundTasks,x_admin_key:str=Header(default="")):
    if x_admin_key!=settings().admin_api_key: raise HTTPException(401,"Unauthorised")
    background_tasks.add_task(run_reenrichment); return {"message":"Re-enrichment started"}
