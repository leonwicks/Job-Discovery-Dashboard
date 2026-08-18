from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field, HttpUrl
from .models import RoleFamily, Seniority, WorkplaceType
class LocationExtraction(BaseModel): city: Optional[str]=None; country: Optional[str]=None
class SalaryExtraction(BaseModel): stated: bool=False; minimum: Optional[float]=None; maximum: Optional[float]=None; currency: Optional[str]=None; period: Optional[str]=None
class JobEnrichment(BaseModel):
    is_relevant: bool; role_family: RoleFamily; seniority: Seniority=Seniority.unspecified; job_summary: str=Field(max_length=1200); responsibilities: list[str]=[]; essential_requirements: list[str]=[]; preferred_requirements: list[str]=[]; skills: list[str]=[]; workplace_type: WorkplaceType=WorkplaceType.unspecified; location: LocationExtraction=LocationExtraction(); salary: SalaryExtraction=SalaryExtraction()
class CompanyOut(BaseModel): model_config=ConfigDict(from_attributes=True); id:int; name:str; slug:str; primary_industry:Optional[str]=None; secondary_industry:Optional[str]=None; company_summary:Optional[str]=None; logo_url:Optional[str]=None
class JobCard(BaseModel):
    id:int; title:str; location_raw:Optional[str]; city:Optional[str]; workplace_type:WorkplaceType; role_family:Optional[RoleFamily]; seniority:Seniority; job_summary:Optional[str]; date_posted:Optional[datetime]; date_discovered:datetime; company:CompanyOut
class JobsPage(BaseModel): items:list[JobCard]; page:int; page_size:int; total:int; total_pages:int
class JobDetail(JobCard):
    application_url:Optional[str]; source_url:str; salary_raw:Optional[str]; salary_min:Optional[float]; salary_max:Optional[float]; salary_currency:Optional[str]; salary_period:Optional[str]; responsibilities:list[str]; essential_requirements:list[str]; preferred_requirements:list[str]; skills:list[str]
